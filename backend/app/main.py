from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.config import Settings
from app.controllers import dashboard, tickets
from app.database import build_database, initialize
from app.errors import AppError
from app.services.ai.classifiers import build_classifier

CONTRACT = Path(__file__).resolve().parents[2] / "docs" / "openapi.yaml"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    engine, sessions = build_database(settings.database_url)

    @asynccontextmanager
    async def lifespan(app):
        initialize(engine)
        yield
        engine.dispose()

    app = FastAPI(title="AI Ticket Management", lifespan=lifespan, redoc_url=None)
    app.state.sessions = sessions
    app.state.engine = engine
    app.state.classifier = build_classifier(settings)
    app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type"], expose_headers=["X-Total-Count", "X-Page", "X-Page-Size"])

    def safe_error(status, code, message):
        return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})

    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError):
        return safe_error(exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc):
        return safe_error(422, "VALIDATION_ERROR", "Invalid request. Check fields, lengths, enum values and identifier.")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc):
        return safe_error(exc.status_code, "HTTP_ERROR", "Request could not be completed.")

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc):
        return safe_error(500, "INTERNAL_ERROR", "An internal error occurred.")

    app.include_router(tickets.router)
    app.include_router(dashboard.router)

    def canonical_openapi():
        spec = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
        spec["x-ai-mode"] = app.state.classifier.source
        return spec

    app.openapi = canonical_openapi
    return app


app = create_app()
