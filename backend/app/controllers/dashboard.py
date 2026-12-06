from typing import Annotated

from fastapi import APIRouter, Depends

from app.controllers.dependencies import dashboard_service
from app.schemas.tickets import Stats
from app.services.dashboard import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=Stats, operation_id="dashboard_stats")
def dashboard_stats(service: Annotated[DashboardService, Depends(dashboard_service)]):
    return service.stats()
