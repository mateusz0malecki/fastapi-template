import logging
import subprocess
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.auth import router as auth_router
from routers.health import router as health_router
from routers.users import router as user_router
from utils.trace import get_trace_id, new_trace_id, set_trace_id

logger = logging.getLogger(__name__)


class TraceMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        set_trace_id(new_trace_id())

        async def send_with_trace(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"x-trace-id", get_trace_id().encode()))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_trace)


@asynccontextmanager
async def lifespan(app: FastAPI):
    subprocess.run(["alembic", "upgrade", "head"])
    yield
    logger.info("Shutting down application")


def create_app() -> FastAPI:
    app = FastAPI(
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        version="0.1.0",
        title="FastAPI Template",
        lifespan=lifespan,
        swagger_ui_parameters={"displayRequestDuration": True},
    )

    app.add_middleware(TraceMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth_router)
    app.include_router(health_router)
    app.include_router(user_router)

    return app
