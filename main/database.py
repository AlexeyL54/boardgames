"""Функции подключения к MongoDB и подготовки индексов коллекции."""

import os

from pymongo import MongoClient
from pymongo.collection import Collection


def connect_database() -> tuple[MongoClient, Collection]:
    """Подключается к MongoDB и подготавливает коллекцию настольных игр.

    Returns:
        Кортеж из клиента MongoDB и коллекции games.

    Raises:
        pymongo.errors.PyMongoError: Если MongoDB недоступна.
    """
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    database_name = os.getenv("MONGO_DATABASE", "boardgames")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    games = client[database_name]["games"]
    games.create_index("title")
    games.create_index("difficulty")
    games.create_index([("min_players", 1), ("max_players", 1)])
    games.create_index("duration_minutes")
    return client, games


def close_database(client: MongoClient | None) -> None:
    """Закрывает клиент MongoDB при завершении приложения.

    Args:
        client: Клиент MongoDB или None, если подключение не создавалось.

    Returns:
        None.
    """
    if client is not None:
        client.close()
