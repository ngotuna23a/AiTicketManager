from dataclasses import dataclass
import hmac
import re

from fastapi import Depends, Header, Request, Response

from app.errors import AppError
from app.repositories.v2_auth import AuthRepository
from app.security.auth import unauthenticated
from app.services.v2.auth import AuthService


@dataclass
class Context:
    session: object
    auth: AuthService
    request: Request


def context(request: Request):
    with request.app.state.sessions() as session:
        yield Context(session, AuthService(AuthRepository(session), request.app.state.settings, request.app.state.clock), request)


def actor(ctx: Context = Depends(context), authorization: str | None = Header(default=None)):
    match = re.fullmatch(r'Bearer ([A-Za-z0-9._-]{1,8192})', authorization or '')
    if not match:
        raise unauthenticated()
    return ctx.auth.current(match[1])


def origin(request: Request):
    if request.headers.get('origin') != request.app.state.settings.frontend_origin:
        raise AppError(403, 'CSRF_ERROR', 'Request origin or CSRF token is invalid.')


def csrf(request: Request, _: None = Depends(origin)):
    cookie = request.cookies.get('csrf_token', '')
    header = request.headers.get('x-csrf-token', '')
    if (not cookie or len(cookie) > 256 or len(header) > 256 or not cookie.isascii()
            or not header.isascii() or not hmac.compare_digest(cookie, header)):
        raise AppError(403, 'CSRF_ERROR', 'Request origin or CSRF token is invalid.')
    return cookie


def cookies(response: Response, bundle, settings):
    response.set_cookie('refresh_token', bundle.refresh, max_age=bundle.max_age,
        path='/api/v2/auth', httponly=True, secure=settings.cookie_secure, samesite='lax')
    response.set_cookie('csrf_token', bundle.csrf, max_age=bundle.max_age,
        path='/', httponly=False, secure=settings.cookie_secure, samesite='lax')


def clear_cookies(response: Response, settings):
    response.delete_cookie('refresh_token', path='/api/v2/auth', httponly=True,
        secure=settings.cookie_secure, samesite='lax')
    response.delete_cookie('csrf_token', path='/', secure=settings.cookie_secure, samesite='lax')
