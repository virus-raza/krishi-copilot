from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.v1.router import api_router
from .config.settings import get_settings
from .core.error_handlers import register_exception_handlers
from .core.logging import configure_logging
from .database.sqlite import initialize_database
from .middleware.request_context import RequestContextMiddleware


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    initialize_database(settings.database_url)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Backend foundation for Krishi Copilot.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware, request_id_header=settings.request_id_header)

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
