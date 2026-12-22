"""Pydantic-схемы входных и выходных данных сервиса отчётов."""

from pydantic import BaseModel, Field

from shared.enums import Difficulty


class DifficultySourceItem(BaseModel):
    """Минимальные сведения об игре для подсчёта статистики.

    Attributes:
        difficulty: Уровень сложности конкретной настольной игры.
    """

    difficulty: Difficulty


class DifficultyReportRequest(BaseModel):
    """Тело POST-запроса с играми, по которым строится отчёт.

    Attributes:
        items: Список игр, каждая представлена уровнем сложности.
        total: Общее число переданных игр.
    """

    items: list[DifficultySourceItem]
    total: int = Field(ge=0)


class DifficultyCount(BaseModel):
    """Количество игр определённого уровня сложности.

    Attributes:
        difficulty: Уровень сложности.
        count: Число игр с этим уровнем.
    """

    difficulty: Difficulty
    count: int


class DifficultyReportResponse(BaseModel):
    """Итоговое распределение коллекции по уровням сложности.

    Attributes:
        items: Количество игр для каждого уровня сложности.
        total_games: Общее число обработанных игр.
    """

    items: list[DifficultyCount]
    total_games: int
