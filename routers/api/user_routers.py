from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.security import HTTPAuthorizationCredentials
from starlette.exceptions import HTTPException as StarletteHTTPException
from common.auth import bearer_scheme, get_current_admin, limit_auth_requests
from models.user import BlockUpdate, LoginData, User, UserCreate, UserProfile
from services.auth_service import create_token, delete_token
from services.users_service import admin_search_users, admin_set_blocked, login, register


class AuthInputRoute(APIRoute):
    def get_route_handler(self):
        route_handler = super().get_route_handler()

        async def handle_request(request: Request) -> Response:
            try:
                return await route_handler(request)
            except (RequestValidationError, StarletteHTTPException) as error:
                if isinstance(error, StarletteHTTPException):
                    if error.status_code != 400 or not isinstance(error.__cause__, UnicodeDecodeError):
                        raise

                detail = [{'loc': ['body'], 'msg': 'Invalid request body', 'type': 'value_error'}]
                return JSONResponse(status_code=422, content={'detail': detail})

        return handle_request


user_router = APIRouter(tags=['Users'])
auth_input_router = APIRouter(route_class=AuthInputRoute)


@auth_input_router.post('/auth/register', status_code=201, dependencies=[Depends(limit_auth_requests)])
def register_user(new_user: UserCreate) -> dict:
    new_user_id = register(new_user)

    if new_user_id is None:
        raise HTTPException(status_code=409, detail='Username or email already exists')

    return {'user_id': new_user_id}


@auth_input_router.post('/auth/login', dependencies=[Depends(limit_auth_requests)])
def login_user(data: LoginData, response: Response,
               credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> dict:
    user = login(data)

    if user is None:
        raise HTTPException(status_code=401, detail='Invalid username or password')

    old_token = credentials.credentials if credentials else None
    token = create_token(user.user_id, old_token)

    if token is None:
        raise HTTPException(status_code=401, detail='Invalid username or password')

    response.headers['Cache-Control'] = 'no-store'
    return {'access_token': token, 'token_type': 'bearer'}


user_router.include_router(auth_input_router)


@user_router.post('/auth/logout', status_code=204)
def logout_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> None:
    if credentials is None:
        raise HTTPException(status_code=401, detail='Not authenticated', headers={'WWW-Authenticate': 'Bearer'})

    delete_token(credentials.credentials)


@user_router.get('/api/v1/admin/users', response_model=list[UserProfile])
def admin_search(search: str = Query('', max_length=30), limit: int = Query(20, ge=1, le=100),
                 offset: int = Query(0, ge=0, le=2147483647),
                 current_user: User = Depends(get_current_admin)) -> list[UserProfile]:
    users = admin_search_users(current_user, search, limit, offset)

    if users is None:
        raise HTTPException(status_code=403, detail='Admin access required')

    return users


@user_router.patch('/api/v1/admin/users/{user_id}')
def admin_block_user(data: BlockUpdate, user_id: int = Path(..., ge=1, le=2147483647),
                     current_user: User = Depends(get_current_admin)) -> dict:
    success, error = admin_set_blocked(current_user, user_id, data.is_blocked)

    if not success:
        status_code = 404 if error == 'User not found' else 403
        raise HTTPException(status_code=status_code, detail=error)

    message = 'User deactivated successfully' if data.is_blocked else 'User activated successfully'
    return {'message': message}
