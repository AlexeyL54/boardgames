"""Зависимости FastAPI для доступа к ресурсам приложения."""

from fastapi import Request
from pymongo.collection import Collection


def get_games_collection(request: Request) -> Collection:
    """Возвращает коллекцию игр из состояния приложения.

    Args:
        request: Текущий HTTP-запрос.

    Returns:
        Коллекция MongoDB, содержащая настольные игры.
    """
    return request.app.state.games
