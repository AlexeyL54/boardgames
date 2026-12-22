"""Единый обработчик ошибок и регистрация исключений FastAPI."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from errors import AppError

logger = logging.getLogger(__name__)


async def handle_error(request: Request, exc: Exception) -> JSONResponse:
    """Преобразует прикладные, validation и системные ошибки в общий JSON.

    Args:
        request: Входящий HTTP-запрос.
        exc: Возникшее исключение.

    Returns:
        JSON-ответ с единообразной структурой ошибки.
    """
    if isinstance(exc, AppError):
        status_code, code, message, details = (
            exc.status_code,
            exc.code,
            exc.message,
            exc.details,
        )
    elif isinstance(exc, RequestValidationError):
        status_code, code, message = (
            422,
            "VALIDATION_ERROR",
            "Переданы некорректные данные",
        )
        details = [
            {
                "field": ".".join(
                    str(part)
                    for part in error["loc"]
                    if part not in {"body", "query", "path"}
                ),
                "message": error["msg"],
            }
            for error in exc.errors()
        ]
    else:
        logger.exception(
            "Необработанная ошибка при обработке %s %s",
            request.method,
            request.url.path,
            exc_info=(type(exc), exc, exc.__traceback__),
        )
        status_code, code, message, details = (
            500,
            "INTERNAL_ERROR",
            "Внутренняя ошибка сервера",
            None,
        )

    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "details": details}},
    )


def register_error_handlers(app: FastAPI) -> None:
    """Подключает единый обработчик ко всем классам ошибок API.

    Args:
        app: Экземпляр FastAPI-приложения.

    Returns:
        None.
    """
    app.add_exception_handler(AppError, handle_error)
    app.add_exception_handler(RequestValidationError, handle_error)
    app.add_exception_handler(Exception, handle_error)
