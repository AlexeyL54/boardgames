"""HTTP-маршруты публичного и внутреннего API коллекции настольных игр."""

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import HTMLResponse
from pymongo.collection import Collection

from client import fetch_difficulty_report
from deps import get_games_collection
import repository
from shared.enums import Difficulty
from shared.schemas.common import GameListResponse
from shared.schemas.game import (
    GameCreate,
    GameReportSourceResponse,
    GameResponse,
    GameUpdate,
)
from shared.schemas.report import DifficultyReportResponse

page_router = APIRouter()
router = APIRouter(prefix="/api")
internal_router = APIRouter(prefix="/internal")


@page_router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index(request: Request) -> HTMLResponse:
    """Отображает главную страницу веб-интерфейса.

    Args:
        request: Текущий HTTP-запрос.

    Returns:
        HTML-ответ с шаблоном главной страницы.
    """
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="index.html",
    )


@router.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    """Проверяет доступность основного сервиса.

    Returns:
        Словарь со статусом сервиса.
    """
    return {"status": "ok"}


@router.post(
    "/games",
    response_model=GameResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Games"],
)
def create_game(
    payload: GameCreate, games: Collection = Depends(get_games_collection)
) -> dict:
    """Создаёт игру в коллекции.

    Args:
        payload: Проверенные данные новой игры.
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Созданная игра.
    """
    return repository.create_game(games, payload)


@router.get("/games", response_model=GameListResponse, tags=["Games"])
def list_games(
    q: str | None = Query(default=None, description="Поиск по названию"),
    players: int | None = Query(default=None, ge=1, le=100),
    max_duration: int | None = Query(default=None, ge=1, le=1440),
    difficulty: Difficulty | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    games: Collection = Depends(get_games_collection),
) -> dict:
    """Возвращает страницу коллекции с поиском и фильтрами.

    Args:
        q: Поисковая подстрока названия.
        players: Требуемое число игроков.
        max_duration: Максимальная длительность партии.
        difficulty: Уровень сложности.
        limit: Размер страницы.
        offset: Смещение страницы.
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Страница игр и метаданные пагинации.
    """
    return repository.list_games(
        games, q, players, max_duration, difficulty, limit, offset
    )


@router.get("/games/{game_id}", response_model=GameResponse, tags=["Games"])
def get_game(game_id: str, games: Collection = Depends(get_games_collection)) -> dict:
    """Возвращает одну игру по идентификатору.

    Args:
        game_id: Идентификатор игры из URL.
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Найденная игра.
    """
    return repository.get_game(games, game_id)


@router.patch("/games/{game_id}", response_model=GameResponse, tags=["Games"])
def update_game(
    game_id: str, payload: GameUpdate, games: Collection = Depends(get_games_collection)
) -> dict:
    """Частично обновляет данные существующей игры.

    Args:
        game_id: Идентификатор игры из URL.
        payload: Поля для обновления.
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Обновлённая игра.
    """
    return repository.update_game(games, game_id, payload)


@router.delete(
    "/games/{game_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Games"]
)
def delete_game(
    game_id: str, games: Collection = Depends(get_games_collection)
) -> Response:
    """Удаляет игру по идентификатору.

    Args:
        game_id: Идентификатор игры из URL.
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Пустой ответ со статусом 204.
    """
    repository.delete_game(games, game_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@internal_router.get(
    "/games/report-source", response_model=GameReportSourceResponse, tags=["Internal"]
)
def report_source(games: Collection = Depends(get_games_collection)):
    """Предоставляет сервису отчётов данные об уровнях сложности.

    Args:
        games: Коллекция игр, внедряемая FastAPI.

    Returns:
        Список уровней сложности и общее количество игр.
    """
    return repository.get_report_source(games)


@router.get(
    "/reports/difficulty", response_model=DifficultyReportResponse, tags=["Reports"]
)
async def difficulty_report(request: Request) -> DifficultyReportResponse:
    """Получает агрегированный отчёт от отдельного сервиса аналитики.

    Args:
        request: HTTP-запрос с доступом к состоянию приложения.

    Returns:
        Отчёт о количестве игр каждого уровня сложности.
    """
    return await fetch_difficulty_report(request)
