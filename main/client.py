"""HTTP-клиент для передачи данных из Main в сервис отчётов."""

import httpx
from fastapi import Request

from errors import ReportServiceError, ReportServiceTimeoutError
from shared.schemas.report import DifficultyReportRequest, DifficultyReportResponse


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
    internal_url = request.app.state.main_service_internal_url
    report_url = request.app.state.report_service_url
    try:
        source_response = await request.app.state.report_http.get(
            f"{internal_url}/internal/games/report-source"
        )
        source_response.raise_for_status()
        source_data = source_response.json()
        payload = DifficultyReportRequest.model_validate(source_data)

        response = await request.app.state.report_http.post(
            f"{report_url}/api/reports/difficulty",
            json=payload.model_dump(mode="json"),
        )
        response.raise_for_status()
        return DifficultyReportResponse.model_validate(response.json())
    except httpx.TimeoutException as exc:
        raise ReportServiceTimeoutError() from exc
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise ReportServiceError() from exc
