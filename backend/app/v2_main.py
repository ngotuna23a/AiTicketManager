"""Secured v2 composition root. Never mounts the auth-free legacy routers."""
from contextlib import asynccontextmanager
from pathlib import Path
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException
import yaml

from app.controllers import v2_accounts, v2_auth, v2_tickets
from app.controllers.v2_dependencies import clear_cookies
from app.errors import AppError
from app.security.http import BodyLimitMiddleware
from app.v2_config import V2Settings, provider_key
from app.v2_database import build_database, initialize

CONTRACT = Path(__file__).resolve().parents[2] / 'docs/v2/openapi.yaml'


def create_app(settings=None, *, clock=time.time, key_loader=provider_key, provider_factory=None):
    settings = settings or V2Settings()
    engine, sessions, path = build_database(settings.database_url)

    @asynccontextmanager
    async def lifespan(app):
        settings.validate()
        initialize(engine, path)
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title='AI Customer Support System', version='2.2.0', lifespan=lifespan, redoc_url=None)
    app.state.settings, app.state.engine, app.state.sessions = settings, engine, sessions
    app.state.clock, app.state.key_loader, app.state.provider_factory = clock, key_loader, provider_factory
    app.add_middleware(BodyLimitMiddleware)
    app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_credentials=True,
        allow_methods=['GET','POST','PUT','PATCH','DELETE'], allow_headers=['Authorization','Content-Type','X-CSRF-Token','Idempotency-Key'])

    def safe_error(request, status, code, message):
        response = JSONResponse({'code':code,'message':message}, status_code=status)
        if status == 401:
            response.headers['WWW-Authenticate'] = 'Bearer'
            if request.url.path in ('/api/v2/auth/refresh','/api/v2/auth/logout'):
                clear_cookies(response, settings)
        if status == 429:
            response.headers['Retry-After'] = '900'
        return response

    @app.exception_handler(AppError)
    async def application_error(request: Request, exc):
        return safe_error(request, exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc):
        return safe_error(request, 422, 'VALIDATION_ERROR', 'Invalid request. Check fields, lengths and allowed values.')

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc):
        return safe_error(request, exc.status_code, 'HTTP_ERROR', 'Request could not be completed.')

    @app.exception_handler(OperationalError)
    async def busy_error(request: Request, exc):
        return safe_error(request, 503, 'DATABASE_UNAVAILABLE', 'Database temporarily unavailable. Reload before retrying.')

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc):
        return safe_error(request, 500, 'INTERNAL_ERROR', 'An internal error occurred.')

    app.include_router(v2_auth.router)
    app.include_router(v2_accounts.router)
    app.include_router(v2_tickets.router)

    def canonical_openapi():
        spec = yaml.safe_load(CONTRACT.read_text(encoding='utf-8'))
        spec['x-ai-mode'] = settings.ai_mode.upper()
        return spec
    app.openapi = canonical_openapi
    return app


app = create_app()
