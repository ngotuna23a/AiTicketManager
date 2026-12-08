"""ADMIN-only account surface; credentials are accepted only for STAFF creation."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request

from app.controllers.v2_dependencies import Context, actor, context
from app.errors import AppError
from app.schemas.v2 import AccountPage, AccountPatch, Register, Role, UserRead
from app.security.auth import Actor

router = APIRouter(prefix='/api/v2/admin/users', tags=['Administration'])
Ctx = Annotated[Context, Depends(context)]
Current = Annotated[Actor, Depends(actor)]


@router.get('', response_model=AccountPage, operation_id='listAccounts')
def accounts(request: Request, ctx: Ctx, current: Current, search: Annotated[str, Query(max_length=200, pattern=r'^[^\x00]*$')] = '',
             role: Role | None = None, active: Literal['true', 'false'] | None = None,
             page: Annotated[int, Query(ge=1, le=1000000)] = 1,
             page_size: Annotated[int, Query(ge=1, le=100)] = 25):
    if set(request.query_params) - {'search','role','active','page','page_size'}:
        raise AppError(422, 'VALIDATION_ERROR', 'Unsupported account filter.')
    return ctx.auth.accounts(current, search, role, None if active is None else active == 'true', page, page_size)


@router.post('', response_model=UserRead, status_code=201, operation_id='createStaff')
def create_staff(data: Register, ctx: Ctx, current: Current):
    return ctx.auth.create_staff(current, data)


@router.patch('/{id}', response_model=UserRead, operation_id='updateAccount')
def update_account(id: str, data: AccountPatch, ctx: Ctx, current: Current):
    return ctx.auth.update_account(current, id, data)
