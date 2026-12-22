"""Команда заполнения MongoDB демонстрационными настольными играми."""

import os
from datetime import datetime, timezone

from bson import ObjectId
from pymongo import MongoClient

SAMPLES = [
    {
        "title": "Каркассон",
        "description": "Стратегическая игра о создании средневекового ландшафта.",
        "min_players": 2,
        "max_players": 5,
        "duration_minutes": 35,
        "difficulty": "easy",
        "genres": ["strategy", "tile-placement"],
        "attributes": [{"name": "Возраст", "value": "7+"}],
    },
    {
        "title": "Крылья",
        "description": "Игра о птицах и природных заповедниках.",
        "min_players": 1,
        "max_players": 5,
        "duration_minutes": 70,
        "difficulty": "medium",
        "genres": ["strategy", "engine-building"],
        "attributes": [{"name": "Возраст", "value": "10+"}],
    },
    {
        "title": "7 Чудес",
        "description": "Карточная цивилизационная стратегия.",
        "min_players": 3,
        "max_players": 7,
        "duration_minutes": 30,
        "difficulty": "medium",
        "genres": ["strategy", "card-game"],
        "attributes": [],
    },
    {
        "title": "Пандемия",
        "description": "Кооперативная игра о борьбе с эпидемиями.",
        "min_players": 2,
        "max_players": 4,
        "duration_minutes": 45,
        "difficulty": "medium",
        "genres": ["cooperative", "strategy"],
        "attributes": [],
    },
    {
        "title": "Азул",
        "description": "Абстрактная игра по выкладыванию плиток.",
        "min_players": 2,
        "max_players": 4,
        "duration_minutes": 40,
        "difficulty": "easy",
        "genres": ["abstract", "family"],
        "attributes": [],
    },
    {
        "title": "Terraforming Mars",
        "description": "Большая стратегия о преобразовании Марса.",
        "min_players": 1,
        "max_players": 5,
        "duration_minutes": 120,
        "difficulty": "hard",
        "genres": ["strategy", "engine-building"],
        "attributes": [],
    },
    {
        "title": "Билет на поезд: Европа",
        "description": "Семейная игра о железнодорожных маршрутах.",
        "min_players": 2,
        "max_players": 5,
        "duration_minutes": 60,
        "difficulty": "easy",
        "genres": ["family", "route-building"],
        "attributes": [],
    },
    {
        "title": "Эверделл",
        "description": "Стратегическая игра о лесном городе.",
        "min_players": 1,
        "max_players": 4,
        "duration_minutes": 80,
        "difficulty": "medium",
        "genres": ["strategy", "worker-placement"],
        "attributes": [],
    },
]


def seed() -> None:
    """Добавляет демо-игры, не создавая дубликаты по названию.

    Returns:
        None.
    """
    client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
    try:
        collection = client[os.getenv("MONGO_DATABASE", "boardgames")]["games"]
        now = datetime.now(timezone.utc)
        for item in SAMPLES:
            collection.update_one(
                {"title": item["title"]},
                {
                    "$setOnInsert": {
                        **item,
                        "_id": ObjectId(),
                        "created_at": now,
                        "updated_at": now,
                    }
                },
                upsert=True,
            )
        print(f"Seed complete. Games in collection: {collection.count_documents({})}")
    finally:
        client.close()


if __name__ == "__main__":
    seed()
