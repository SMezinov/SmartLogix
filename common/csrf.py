from secrets import compare_digest, token_urlsafe

from fastapi import HTTPException, Request


def csrf_context(request: Request) -> dict:
    token = request.session.get('csrf_token')

    if token is None:
        token = token_urlsafe(32)
        request.session['csrf_token'] = token

    return {'csrf_token': token}


def verify_csrf(request: Request, submitted_token: str | None) -> None:
    expected_token = request.session.get('csrf_token')

    if (isinstance(expected_token, str) and isinstance(submitted_token, str)
            and submitted_token.isascii() and compare_digest(expected_token, submitted_token)):
        return

    raise HTTPException(status_code=403, detail='Invalid CSRF token')
