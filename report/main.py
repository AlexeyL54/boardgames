"""Точка входа сервиса аналитики настольных игр."""

from fastapi import FastAPI

from shared.enums import Difficulty
from shared.schemas.report import (
    DifficultyCount,
    DifficultyReportRequest,
    DifficultyReportResponse,
)

app = FastAPI(
    title="Boardgames Report API",
    version="1.0.0",
    description="Сервис аналитических отчётов",
)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    """Проверяет доступность сервиса отчётов.

    Returns:
        Словарь со статусом сервиса.
    """
    return {"status": "ok"}


@app.post(
    "/api/reports/difficulty",
    response_model=DifficultyReportResponse,
    tags=["Reports"],
)
async def difficulty_report(
    payload: DifficultyReportRequest,
) -> DifficultyReportResponse:
    """Рассчитывает статистику по играм из тела POST-запроса.

    Args:
        payload: Список игр с указанными уровнями сложности.

    Returns:
        Количество игр для каждого уровня сложности и общий итог.
    """
    counts = {difficulty: 0 for difficulty in Difficulty}
    for item in payload.items:
        counts[item.difficulty] += 1

    return DifficultyReportResponse(
        items=[
            DifficultyCount(difficulty=level, count=count)
            for level, count in counts.items()
        ],
        total_games=len(payload.items),
    )
