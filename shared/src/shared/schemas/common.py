"""Общие схемы ответов API, используемые несколькими маршрутами."""

from pydantic import BaseModel, Field

from shared.schemas.game import GameResponse


class GameListResponse(BaseModel):
    """Страница результатов поиска по коллекции игр.

    Attributes:
        items: Игры, вошедшие в текущую страницу.
        total: Общее число игр, удовлетворяющих фильтрам.
        limit: Максимальное число элементов на странице.
        offset: Число пропущенных элементов.
    """

    items: list[GameResponse]
    total: int
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)


class ErrorDetail(BaseModel):
    """Стандартизированные сведения об одной ошибке API.

    Attributes:
        code: Машинно-читаемый код ошибки.
        message: Человекочитаемое описание.
        details: Дополнительные сведения, если они доступны.
    """

    code: str
    message: str
    details: list[dict] | None = None


class ErrorResponse(BaseModel):
    """Обёртка единого ответа API с ошибкой.

    Attributes:
        error: Структурированное описание возникшей ошибки.
    """

    error: ErrorDetail
