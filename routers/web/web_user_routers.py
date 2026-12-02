from fastapi import APIRouter, Depends, Form, HTTPException, Path, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from common.auth import COOKIE_SECURE, get_web_current_user, limit_auth_requests
from common.csrf import csrf_context, verify_csrf
from models.user import LoginData, UserCreate
from services.auth_service import EXPIRE_MINUTES, create_token, delete_token
from services.users_service import admin_search_users, admin_set_blocked, login, register


web_user_router = APIRouter(tags=['Web Users'], include_in_schema=False)
templates = Jinja2Templates(directory='templates', context_processors=[csrf_context])


async def read_auth_form(request: Request) -> dict:
    async with request.form() as form:
        return dict(form)


@web_user_router.get('/', response_class=HTMLResponse)
def home(request: Request):
    current_user = get_web_current_user(request)
    return templates.TemplateResponse(request=request, name='index.html', context={'current_user': current_user})


@web_user_router.get('/register', response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name='register.html',
                                      context={'username': '', 'first_name': '', 'last_name': '', 'email': ''})


@web_user_router.post('/register')
def register_user(request: Request, form: dict = Depends(read_auth_form)):
    verify_csrf(request, form.get('csrf_token'))
    limit_auth_requests(request)

    fields = dict(form)
    fields.pop('csrf_token')
    context = {'username': form.get('username', ''), 'first_name': form.get('first_name', ''),
               'last_name': form.get('last_name', ''), 'email': form.get('email', '')}

    try:
        new_user = UserCreate.model_validate(fields)
    except ValidationError:
        context['error'] = 'Invalid registration data'
        return templates.TemplateResponse(request=request, name='register.html', context=context, status_code=422)

    created_user_id = register(new_user)

    if created_user_id is None:
        context['error'] = 'Username or email already exists'
        return templates.TemplateResponse(request=request, name='register.html', context=context, status_code=409)

    return RedirectResponse(url='/login', status_code=303)


@web_user_router.get('/login', response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name='login.html', context={'username': ''})


@web_user_router.post('/login')
def login_user(request: Request, username: str = Form(''), password: str = Form(''), csrf_token: str = Form('')):
    verify_csrf(request, csrf_token)
    limit_auth_requests(request)
    context = {'username': username}

    try:
        login_data = LoginData(username=username, password=password)
    except ValidationError:
        context['error'] = 'Invalid login data'
        return templates.TemplateResponse(request=request, name='login.html', context=context, status_code=422)

    user = login(login_data)
    token = None

    if user is not None:
        token = create_token(user.user_id, request.cookies.get('access_token'))

    if token is None:
        context['error'] = 'Invalid username or password'
        return templates.TemplateResponse(request=request, name='login.html', context=context, status_code=401)

    request.session.clear()
    response = RedirectResponse(url='/', status_code=303)
    response.set_cookie('access_token', token, httponly=True, secure=COOKIE_SECURE,
                        samesite='lax', max_age=EXPIRE_MINUTES * 60)

    return response


@web_user_router.post('/logout')
def logout_user(request: Request, csrf_token: str = Form('')):
    verify_csrf(request, csrf_token)

    token = request.cookies.get('access_token')
    if token:
        delete_token(token)

    request.session.clear()
    response = RedirectResponse(url='/', status_code=303)
    response.delete_cookie('access_token', httponly=True, secure=COOKIE_SECURE, samesite='lax')

    return response


@web_user_router.get('/admin/users', response_class=HTMLResponse)
def admin_search(request: Request, search: str = Query('', max_length=30), limit: int = Query(20, ge=1, le=100),
                 offset: int = Query(0, ge=0, le=2147483647)):
    current_user = get_web_current_user(request)

    if current_user is None:
        return RedirectResponse(url='/login', status_code=303)

    users = admin_search_users(current_user, search, limit + 1, offset)

    if users is None:
        raise HTTPException(status_code=403, detail='Admin access required')

    message = request.session.pop('success_message', None)
    error = request.session.pop('error_message', None)

    return templates.TemplateResponse(
        request=request, name='admin_panel.html',
        context={'error': error, 'message': message, 'current_user': current_user, 'users': users[:limit],
                 'search': search, 'limit': limit, 'offset': offset, 'has_next': len(users) > limit}
    )


@web_user_router.post('/admin/users/{user_id}/status')
def admin_block(request: Request, user_id: int = Path(..., ge=1, le=2147483647),
                is_active: bool = Form(...), csrf_token: str = Form('')):
    verify_csrf(request, csrf_token)

    current_user = get_web_current_user(request)

    if current_user is None:
        return RedirectResponse(url='/login', status_code=303)

    if not current_user.is_admin():
        raise HTTPException(status_code=403, detail='Admin access required')

    success, error = admin_set_blocked(current_user, user_id, not is_active)

    if success:
        request.session['success_message'] = 'User activated successfully' if is_active else 'User deactivated successfully'
    else:
        request.session['error_message'] = error

    return RedirectResponse(url='/admin/users', status_code=303)