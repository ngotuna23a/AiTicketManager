from fastapi import Depends, Request

from app.repositories.tickets import TicketRepository
from app.services.dashboard import DashboardService
from app.services.tickets import TicketService


def repository(request: Request):
    with request.app.state.sessions() as session:
        try:
            yield TicketRepository(session)
        finally:
            session.rollback()


def ticket_service(request: Request, repo=Depends(repository)):
    return TicketService(repo, request.app.state.classifier)


def dashboard_service(repo=Depends(repository)):
    return DashboardService(repo)
