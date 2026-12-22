"""HTTP-клиент для передачи данных из Main в сервис отчётов."""

import httpx
from fastapi import Request

from errors import ReportServiceError, ReportServiceTimeoutError
from shared.schemas.report import DifficultyReportResponse
import repository


async def fetch_difficulty_report(request: Request) -> DifficultyReportResponse:
    """Получает игры у Main и передаёт их сервису отчётов методом POST.

    Args:
        request: HTTP-запрос с доступом к ресурсам состояния приложения.

    Returns:
        Валидированный ответ сервиса отчётов.

    Raises:
        ReportServiceTimeoutError: Если сервис не ответил вовремя.
        ReportServiceError: Если сервис вернул ошибку или некорректные данные.
    """
    report_url = request.app.state.report_service_url

    try:
        payload = repository.get_report_source(request.app.state.games)

        response = await request.app.state.report_http.post(
            f"{report_url}/api/reports/difficulty",
            json=payload.model_dump(mode="json"),
        )
        response.raise_for_status()

        return DifficultyReportResponse.model_validate(response.json())

    except httpx.TimeoutException as exc:
        raise ReportServiceTimeoutError() from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise ReportServiceError() from exc
