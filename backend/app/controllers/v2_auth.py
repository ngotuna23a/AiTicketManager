from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response

from app.controllers.v2_dependencies import Context, actor, clear_cookies, context, cookies, csrf, origin
from app.repositories.v2_auth import user_dto
from app.schemas.v2 import Access, Login, Register, UserRead
from app.security.auth import Actor

router = APIRouter(prefix='/api/v2/auth', tags=['Authentication'])
Ctx = Annotated[Context, Depends(context)]


@router.post('/register', response_model=UserRead, status_code=201, operation_id='registerCustomer', dependencies=[Depends(origin)])
def register(data: Register, request: Request, ctx: Ctx):
    return ctx.auth.register(data, request.client.host if request.client else 'unknown')


@router.post('/login', response_model=Access, operation_id='login', dependencies=[Depends(origin)])
def login(data: Login, request: Request, response: Response, ctx: Ctx):
    bundle = ctx.auth.login(data, request.client.host if request.client else 'unknown')
    cookies(response, bundle, request.app.state.settings)
    return bundle.access


@router.post('/refresh', response_model=Access, operation_id='refresh')
def refresh(request: Request, response: Response, ctx: Ctx, token: Annotated[str, Depends(csrf)]):
    bundle = ctx.auth.refresh(request.cookies.get('refresh_token'), token)
    cookies(response, bundle, request.app.state.settings)
    return bundle.access


@router.post('/logout', status_code=204, operation_id='logout')
def logout(request: Request, ctx: Ctx, token: Annotated[str, Depends(csrf)]):
    ctx.auth.logout(request.cookies.get('refresh_token'), token)
    response = Response(status_code=204)
    clear_cookies(response, request.app.state.settings)
    return response


@router.get('/me', response_model=UserRead, operation_id='currentUser')
def me(ctx: Ctx, current: Annotated[Actor, Depends(actor)]):
    return user_dto(ctx.auth.repo.user(current.user_id))
