"""Pydantic-схемы создания, изменения и представления настольных игр."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from shared.enums import Difficulty


class GameAttribute(BaseModel):
    """Дополнительная характеристика настольной игры.

    Attributes:
        name: Название характеристики.
        value: Текстовое значение характеристики.
    """

    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=60)
    value: str = Field(min_length=1, max_length=200)


class GameCreate(BaseModel):
    """Данные для создания настольной игры.

    Attributes:
        title: Название игры.
        description: Описание игры.
        min_players: Минимальное число игроков.
        max_players: Максимальное число игроков.
        duration_minutes: Ориентировочная длительность партии.
        difficulty: Уровень сложности.
        genres: Список жанров.
        attributes: Дополнительные характеристики.
    """

    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=5000)
    min_players: int = Field(ge=1, le=100)
    max_players: int = Field(ge=1, le=100)
    duration_minutes: int = Field(ge=1, le=1440)
    difficulty: Difficulty
    genres: list[str] = Field(default_factory=list, max_length=30)
    attributes: list[GameAttribute] = Field(default_factory=list, max_length=50)

    @field_validator("genres")
    @classmethod
    def clean_genres(cls, values: list[str]) -> list[str]:
        """Очищает жанры и проверяет длину и уникальность значений.

        Args:
            values: Исходный список жанров.

        Returns:
            Нормализованный список жанров.
        """
        cleaned = [v.strip() for v in values if v.strip()]
        if any(len(v) > 40 for v in cleaned):
            raise ValueError("Длина жанра не должна превышать 40 символов")
        if len({v.casefold() for v in cleaned}) != len(cleaned):
            raise ValueError("Жанры не должны повторяться")
        return cleaned

    @model_validator(mode="after")
    def validate_players_range(self) -> "GameCreate":
        """Проверяет диапазон игроков и уникальность названий атрибутов.

        Returns:
            Валидированный экземпляр GameCreate.
        """
        if self.min_players > self.max_players:
            raise ValueError(
                "Минимальное число игроков не может превышать максимальное"
            )
        names = [a.name.casefold() for a in self.attributes]
        if len(names) != len(set(names)):
            raise ValueError("Названия характеристик не должны повторяться")
        return self


class GameUpdate(BaseModel):
    """Набор необязательных полей для частичного обновления игры.

    Attributes:
        title: Новое название игры.
        description: Новое описание.
        min_players: Новое минимальное число игроков.
        max_players: Новое максимальное число игроков.
        duration_minutes: Новая длительность партии.
        difficulty: Новый уровень сложности.
        genres: Новый список жанров.
        attributes: Новый список характеристик.
    """

    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    min_players: int | None = Field(default=None, ge=1, le=100)
    max_players: int | None = Field(default=None, ge=1, le=100)
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    difficulty: Difficulty | None = None
    genres: list[str] | None = Field(default=None, max_length=30)
    attributes: list[GameAttribute] | None = Field(default=None, max_length=50)


class GameResponse(BaseModel):
    """Публичное представление сохранённой настольной игры.

    Attributes:
        id: Строковый идентификатор игры.
        title: Название игры.
        description: Описание игры.
        min_players: Минимальное число игроков.
        max_players: Максимальное число игроков.
        duration_minutes: Длительность партии в минутах.
        difficulty: Уровень сложности.
        genres: Жанры игры.
        attributes: Дополнительные характеристики.
        created_at: Дата и время создания записи.
        updated_at: Дата и время последнего изменения.
    """

    id: str
    title: str
    description: str
    min_players: int
    max_players: int
    duration_minutes: int
    difficulty: Difficulty
    genres: list[str]
    attributes: list[GameAttribute]
    created_at: datetime
    updated_at: datetime


class GameReportSourceItem(BaseModel):
    """Минимальные сведения об игре для формирования отчёта.

    Attributes:
        difficulty: Уровень сложности игры.
    """

    difficulty: Difficulty


class GameReportSourceResponse(BaseModel):
    """Ответ внутреннего API с исходными данными для отчёта.

    Attributes:
        items: Уровни сложности всех игр.
        total: Общее число игр.
    """

    items: list[GameReportSourceItem]
    total: int
