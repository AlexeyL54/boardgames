"""Перечисления предметной области настольных игр."""

from enum import StrEnum


class Difficulty(StrEnum):
    """Допустимые уровни сложности настольной игры."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
