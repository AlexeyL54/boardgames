"""Точка входа основного FastAPI-сервиса коллекции настольных игр."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

import httpx
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import close_database, connect_database
from error import register_error_handlers
from router import internal_router, page_router, router

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Создаёт и освобождает внешние ресурсы на протяжении жизни приложения.

    Args:
        app: Экземпляр запускаемого FastAPI-приложения.

    Yields:
        None после инициализации ресурсов; после завершения закрывает их.
    """
    mongo_client, games = connect_database()
    app.state.mongo_client = mongo_client
    app.state.games = games
    app.state.main_service_internal_url = os.getenv("MAIN_SERVICE_INTERNAL_URL", "http://localhost:8000").rstrip("/")
    app.state.report_service_url = os.getenv("REPORT_SERVICE_URL", "http://localhost:8001").rstrip("/")
    app.state.report_http = httpx.AsyncClient(timeout=float(os.getenv("REPORT_SERVICE_TIMEOUT", "5")))
    app.state.templates = Jinja2Templates(directory=BASE_DIR / "templates")
    try:
        yield
    finally:
        await app.state.report_http.aclose()
        close_database(app.state.mongo_client)


app = FastAPI(
    title="Boardgames Main API",
    version="1.0.0",
    description="API личной коллекции настольных игр",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "statics"), name="static")
app.include_router(page_router)
app.include_router(router)
app.include_router(internal_router)
register_error_handlers(app)

