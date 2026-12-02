from os import environ
from threading import Lock
from time import monotonic
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from models.user import User
from services.auth_service import get_user_id_from_token
from services.users_service import get_user_by_id


COOKIE_SECURE = environ.get('COOKIE_SECURE', 'true').lower() != 'false'

bearer_scheme = HTTPBearer(auto_error=False)
auth_attempts = {}
auth_lock = Lock()
auth_window = 0


def limit_auth_requests(request: Request) -> None:
    global auth_window

    address = request.client.host if request.client else ''
    window = int(monotonic() // 60)

    with auth_lock:
        if window != auth_window:
            auth_attempts.clear()
            auth_window = window

        attempts = auth_attempts.get(address, 0)
        if attempts >= 10:
            raise HTTPException(status_code=429, detail='Too many attempts. Try again in a minute.',
                                headers={'Retry-After': '60'})

        auth_attempts[address] = attempts + 1


def resolve_user(token: str | None) -> User | None:
    if not token:
        return None

    user_id = get_user_id_from_token(token)

    if user_id is None:
        return None

    user = get_user_by_id(user_id)

    if user is None or user.is_blocked:
        return None

    return user


def get_viewer(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> User | None:
    if credentials is None:
        return None

    return resolve_user(credentials.credentials)


def get_current_user(user: User | None = Depends(get_viewer)) -> User:
    if user is None:
        raise HTTPException(status_code=401, detail='Not authenticated', headers={'WWW-Authenticate': 'Bearer'})

    return user


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin():
        raise HTTPException(status_code=403, detail='Admin access required')

    return current_user


def get_web_current_user(request: Request) -> User | None:
    token = request.cookies.get('access_token')
    return resolve_user(token)
