from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.controllers.dependencies import ticket_service
from app.schemas.tickets import CategoryCode, Priority, SortOrder, Status, TicketCreate, TicketPatch, TicketRead
from app.services.tickets import TicketService

router = APIRouter(prefix="/tickets", tags=["Tickets"])
Service = Annotated[TicketService, Depends(ticket_service)]
TicketId = Annotated[int, Path(gt=0, le=9223372036854775807)]


@router.post("", response_model=TicketRead, status_code=201, operation_id="create_ticket")
def create_ticket(data: TicketCreate, service: Service):
    return service.create(data)


@router.get("", response_model=list[TicketRead], operation_id="list_tickets")
def list_tickets(
    service: Service, response: Response, status: Status | None = None, priority: Priority | None = None,
    q: Annotated[str | None, Query(max_length=200, pattern=r"^[^\x00]*$")] = None,
    category: CategoryCode | None = None, sort: SortOrder = SortOrder.NEWEST,
    page: Annotated[int | None, Query(ge=1, le=1000000)] = None,
    page_size: Annotated[int | None, Query(ge=1, le=100)] = None,
):
    tickets = service.list(status, priority, q, category, sort, page, page_size)
    if page is not None or page_size is not None:
        response.headers["X-Total-Count"] = str(service.count(status, priority, q, category))
        response.headers["X-Page"] = str(page or 1)
        response.headers["X-Page-Size"] = str(page_size or 10)
    return tickets


@router.get("/{id}", response_model=TicketRead, operation_id="get_ticket")
def get_ticket(id: TicketId, service: Service):
    return service.get(id)


@router.patch("/{id}", response_model=TicketRead, operation_id="update_ticket")
def update_ticket(id: TicketId, data: TicketPatch, service: Service):
    return service.update(id, data)


@router.delete("/{id}", status_code=204, operation_id="delete_ticket")
def delete_ticket(id: TicketId, service: Service):
    service.delete(id)
    return Response(status_code=204)


@router.post("/{id}/classify", response_model=TicketRead, operation_id="classify_ticket")
def classify_ticket(id: TicketId, service: Service):
    return service.classify(id)
