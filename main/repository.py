"""Репозиторий для чтения и изменения документов настольных игр в MongoDB."""

import re
from datetime import datetime, timezone
from typing import Any, Callable, TypeVar

from bson import ObjectId
from pymongo.collection import Collection
from pymongo.errors import PyMongoError
from shared.schemas.report import DifficultyReportRequest

from errors import (
    DatabaseOperationError,
    GameNotFoundError,
    GameValidationError,
    InvalidGameIdError,
)
from shared.enums import Difficulty
from shared.schemas.game import GameCreate, GameUpdate

T = TypeVar("T")


def _run_db_operation(operation: Callable[[], T]) -> T:
    """Выполняет операцию MongoDB и преобразует ошибку драйвера.

    Args:
        operation: Функция, выполняющая операцию с MongoDB.

    Returns:
        Результат переданной операции.

    Raises:
        DatabaseOperationError: При ошибке драйвера MongoDB.
    """
    try:
        return operation()
    except PyMongoError as exc:
        raise DatabaseOperationError() from exc


def _parse_id(game_id: str) -> ObjectId:
    """Проверяет строковый идентификатор и преобразует его в ObjectId.

    Args:
        game_id: Идентификатор игры из URL.

    Returns:
        Валидный идентификатор MongoDB.

    Raises:
        InvalidGameIdError: Если строка не является корректным ObjectId.
    """
    if not ObjectId.is_valid(game_id):
        raise InvalidGameIdError()
    return ObjectId(game_id)


def _to_document_response(document: dict[str, Any]) -> dict[str, Any]:
    """Преобразует документ MongoDB в словарь для Pydantic-схемы.

    Args:
        document: Документ игры из коллекции MongoDB.

    Returns:
        Словарь с публичным строковым полем id вместо _id.
    """
    return {
        "id": str(document["_id"]),
        "title": document["title"],
        "description": document.get("description", ""),
        "min_players": document["min_players"],
        "max_players": document["max_players"],
        "duration_minutes": document["duration_minutes"],
        "difficulty": document["difficulty"],
        "genres": document.get("genres", []),
        "attributes": document.get("attributes", []),
        "created_at": document["created_at"],
        "updated_at": document["updated_at"],
    }


def create_game(games: Collection, payload: GameCreate) -> dict[str, Any]:
    """Создаёт новую игру в коллекции.

    Args:
        games: Коллекция MongoDB с играми.
        payload: Проверенные данные новой игры.

    Returns:
        Созданная игра в формате публичного документа.
    """
    now = datetime.now(timezone.utc)
    document = payload.model_dump(mode="json")
    document.update({"created_at": now, "updated_at": now})
    result = _run_db_operation(lambda: games.insert_one(document))
    document["_id"] = result.inserted_id
    return _to_document_response(document)


def list_games(
    games: Collection,
    q: str | None = None,
    players: int | None = None,
    max_duration: int | None = None,
    difficulty: Difficulty | None = None,
    limit: int = 20,
    offset: int = 0,
) -> dict[str, Any]:
    """Возвращает страницу игр с комбинируемыми фильтрами.

    Args:
        games: Коллекция MongoDB с играми.
        q: Подстрока для поиска по названию.
        players: Число игроков, входящее в диапазон игры.
        max_duration: Максимальная продолжительность партии в минутах.
        difficulty: Уровень сложности.
        limit: Максимальное число элементов на странице.
        offset: Число пропускаемых элементов.

    Returns:
        Словарь с items, total, limit и offset.
    """
    filters: dict[str, Any] = {}
    if q and q.strip():
        filters["title"] = {"$regex": re.escape(q.strip()), "$options": "i"}
    if players is not None:
        filters["min_players"] = {"$lte": players}
        filters["max_players"] = {"$gte": players}
    if max_duration is not None:
        filters["duration_minutes"] = {"$lte": max_duration}
    if difficulty is not None:
        filters["difficulty"] = difficulty.value

    def query() -> dict[str, Any]:
        """Выполняет запрос списка и подсчёт полного числа совпадений.

        Returns:
            Словарь с элементами страницы и параметрами пагинации.
        """
        total = games.count_documents(filters)
        documents = games.find(filters).sort("title", 1).skip(offset).limit(limit)
        return {
            "items": [_to_document_response(doc) for doc in documents],
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    return _run_db_operation(query)


def get_game(games: Collection, game_id: str) -> dict[str, Any]:
    """Находит игру по идентификатору.

    Args:
        games: Коллекция MongoDB с играми.
        game_id: Строковый идентификатор игры.

    Returns:
        Найденная игра в публичном формате.

    Raises:
        InvalidGameIdError: Если идентификатор имеет неверный формат.
        GameNotFoundError: Если игра не существует.
    """
    object_id = _parse_id(game_id)
    document = _run_db_operation(lambda: games.find_one({"_id": object_id}))
    if document is None:
        raise GameNotFoundError()
    return _to_document_response(document)


def update_game(games: Collection, game_id: str, payload: GameUpdate) -> dict[str, Any]:
    """Частично обновляет игру с повторной проверкой бизнес-ограничений.

    Args:
        games: Коллекция MongoDB с играми.
        game_id: Строковый идентификатор обновляемой игры.
        payload: Набор полей для частичного обновления.

    Returns:
        Обновлённая игра в публичном формате.

    Raises:
        InvalidGameIdError: Если идентификатор имеет неверный формат.
        GameNotFoundError: Если игра не существует.
        GameValidationError: Если обновление нарушает бизнес-ограничения.
    """
    object_id = _parse_id(game_id)
    current = _run_db_operation(lambda: games.find_one({"_id": object_id}))
    if current is None:
        raise GameNotFoundError()
    changes = payload.model_dump(exclude_unset=True, mode="json")
    if any(value is None for value in changes.values()):
        raise GameValidationError("Для переданных полей значение null недопустимо")
    merged = {**current, **changes}
    if merged["min_players"] > merged["max_players"]:
        raise GameValidationError(
            "Минимальное число игроков не может превышать максимальное"
        )
    if "attributes" in changes:
        names = [attribute["name"].casefold() for attribute in changes["attributes"]]
        if len(names) != len(set(names)):
            raise GameValidationError("Названия характеристик не должны повторяться")
    if "genres" in changes:
        genres = changes["genres"]
        if len({genre.casefold() for genre in genres}) != len(genres) or any(
            len(genre) > 40 for genre in genres
        ):
            raise GameValidationError(
                "Жанры должны быть уникальными и не длиннее 40 символов"
            )
    if changes:
        changes["updated_at"] = datetime.now(timezone.utc)
        _run_db_operation(
            lambda: games.update_one({"_id": object_id}, {"$set": changes})
        )
    return get_game(games, game_id)


def delete_game(games: Collection, game_id: str) -> None:
    """Удаляет игру из коллекции.

    Args:
        games: Коллекция MongoDB с играми.
        game_id: Строковый идентификатор удаляемой игры.

    Returns:
        None.

    Raises:
        InvalidGameIdError: Если идентификатор имеет неверный формат.
        GameNotFoundError: Если игра не существует.
    """
    object_id = _parse_id(game_id)
    result = _run_db_operation(lambda: games.delete_one({"_id": object_id}))
    if result.deleted_count == 0:
        raise GameNotFoundError()


def get_report_source(games: Collection) -> DifficultyReportRequest:
    """Возвращает минимальный набор данных для сервиса отчётов.

    Args:
        games: Коллекция MongoDB с играми.

    Returns:
        Словарь с уровнями сложности и общим количеством игр.
    """
    documents = _run_db_operation(
        lambda: list(games.find({}, {"difficulty": 1, "_id": 0}))
    )

    return DifficultyReportRequest.model_validate(
        {
            "items": [{"difficulty": document["difficulty"]} for document in documents],
            "total": len(documents),
        }
    )
