from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, Path, Query, Request, Response

from app.controllers.v2_dependencies import Context, actor, context
from app.errors import AppError
from app.repositories.v2_budget import BudgetRepository
from app.repositories.v2_tickets import TicketRepository
from app.schemas.tickets import CategoryCode, Priority, SortOrder, Status, Stats
from app.schemas.v2 import (Classify, TicketCreate, TicketPage, TicketRead, V2TicketPatch,
                           Assignment, MessageCreate, MessagePage, MessagePosted, StaffRead)
from app.security.auth import Actor
from app.services.v2.budget import BudgetGuard
from app.services.v2.tickets import TicketService

router = APIRouter(prefix='/api/v2', tags=['Tickets'])
Ctx = Annotated[Context,Depends(context)]
Current = Annotated[Actor,Depends(actor)]
Id = Annotated[str,Path(pattern=r'^[1-9][0-9]{0,18}$')]


class Dashboard(Stats):
    open: int
    in_progress: int
    resolved: int
    high_priority: int
    resolution_rate: float
    by_category: dict[str,int]


def service(ctx):
    state = ctx.request.app.state
    return TicketService(TicketRepository(ctx.session),ctx.auth,
        BudgetGuard(BudgetRepository(ctx.session),state.settings,state.clock),state.settings,state.key_loader,state.provider_factory)


@router.post('/tickets',response_model=TicketRead,status_code=201,operation_id='createOwnTicket')
def create(data: TicketCreate,ctx: Ctx,current: Current):
    return service(ctx).create(current,data)


@router.get('/tickets',response_model=TicketPage,operation_id='listTickets')
def browse(request: Request,ctx: Ctx,current: Current,status: Status | None=None,priority: Priority | None=None,
           search: Annotated[str|None,Query(max_length=200,pattern=r'^[^\x00]*$')]=None,
           category: CategoryCode|None=None,sort: SortOrder=SortOrder.NEWEST,
           page: Annotated[int,Query(ge=1,le=1000000)]=1,page_size: Annotated[int,Query(ge=1,le=100)]=20,
           assignment: Literal['all','mine','unassigned']='all'):
    if set(request.query_params)-{'status','priority','search','category','sort','page','page_size','assignment'}:
        raise AppError(422,'VALIDATION_ERROR','Unsupported ticket filter.')
    return service(ctx).list(current,status=status,priority=priority,search=search,category=category,sort=sort,page=page,page_size=page_size,assignment=assignment)


@router.get('/tickets/{id}',response_model=TicketRead,operation_id='getTicket')
def get(id: Id,ctx: Ctx,current: Current):
    return service(ctx).get(current,id)


@router.patch('/tickets/{id}',response_model=TicketRead,operation_id='patchTicket')
def patch(id: Id,data: V2TicketPatch,ctx: Ctx,current: Current):
    return service(ctx).update(current,id,data)


@router.delete('/tickets/{id}',status_code=204,operation_id='deleteTicket')
def remove(id: Id,ctx: Ctx,current: Current,expected_version: Annotated[int,Query(ge=1,le=9007199254740991)]):
    service(ctx).delete(current,id,expected_version)
    return Response(status_code=204)


@router.post('/tickets/{id}/classify',response_model=TicketRead,operation_id='classifyTicket')
def classify(id: Id,data: Classify,ctx: Ctx,current: Current,
             key: Annotated[str,Header(alias='Idempotency-Key',min_length=16,max_length=128,pattern=r'^[A-Za-z0-9_-]+$')]):
    return service(ctx).classify(current,id,data.expected_version,key)


@router.get('/staff/assignees',response_model=list[StaffRead],operation_id='listAssignableStaff')
def assignees(ctx: Ctx,current: Current):
    return service(ctx).assignees(current)


@router.put('/tickets/{id}/assignment',response_model=TicketRead,operation_id='assignTicket')
def assign(id: Id,data: Assignment,ctx: Ctx,current: Current):
    return service(ctx).assign(current,id,data)


@router.get('/tickets/{id}/messages',response_model=MessagePage,operation_id='listTicketMessages')
def messages(id: Id,ctx: Ctx,current: Current,
             after_id: Annotated[str|None,Query(pattern=r'^[1-9][0-9]{0,18}$')]=None,
             limit: Annotated[int,Query(ge=1,le=100)]=50):
    if after_id is not None:
        from app.schemas.v2 import identifier
        try:
            identifier(after_id)
        except ValueError:
            raise AppError(422,'INVALID_IDENTIFIER','Invalid cursor.') from None
    return service(ctx).messages(current,id,after_id,limit)


@router.post('/tickets/{id}/messages',response_model=MessagePosted,status_code=201,operation_id='postTicketMessage')
def send_message(id: Id,data: MessageCreate,ctx: Ctx,current: Current):
    return service(ctx).send_message(current,id,data)


@router.get('/dashboard/stats',response_model=Dashboard,operation_id='dashboardStats')
def stats(ctx: Ctx,current: Current):
    return service(ctx).stats(current)
