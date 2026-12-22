"""Типы прикладных исключений основного сервиса."""


class AppError(Exception):
    """Базовая прикладная ошибка, преобразуемая общим обработчиком.

    Attributes:
        status_code: HTTP-статус ответа.
        code: Стабильный машинно-читаемый код ошибки.
        message: Сообщение для клиента API.
        details: Дополнительные сведения об ошибке.
    """

    status_code = 500
    code = "INTERNAL_ERROR"
    message = "Внутренняя ошибка сервера"

    def __init__(
        self, message: str | None = None, details: list[dict] | None = None
    ) -> None:
        """Инициализирует прикладную ошибку.

        Args:
            message: Сообщение, заменяющее стандартное.
            details: Дополнительные сведения об ошибке.

        Returns:
            None.
        """
        self.message = message or type(self).message
        self.details = details
        super().__init__(self.message)


class GameNotFoundError(AppError):
    """Ошибка отсутствия игры с указанным идентификатором."""

    status_code = 404
    code = "GAME_NOT_FOUND"
    message = "Игра с указанным идентификатором не найдена"


class InvalidGameIdError(AppError):
    """Ошибка некорректного формата идентификатора игры."""

    status_code = 400
    code = "INVALID_ID"
    message = "Некорректный идентификатор игры"


class GameValidationError(AppError):
    """Ошибка нарушения бизнес-правил при создании или изменении игры."""

    status_code = 422
    code = "VALIDATION_ERROR"
    message = "Переданы некорректные данные"


class DatabaseOperationError(AppError):
    """Ошибка выполнения операции с базой данных."""

    status_code = 503
    code = "DATABASE_ERROR"
    message = "Не удалось выполнить операцию с базой данных"


class ReportServiceError(AppError):
    """Ошибка ответа или соединения с сервисом отчётов."""

    status_code = 502
    code = "REPORT_SERVICE_ERROR"
    message = "Сервис отчётов временно недоступен"


class ReportServiceTimeoutError(AppError):
    """Ошибка превышения времени ожидания сервиса отчётов."""

    status_code = 504
    code = "REPORT_SERVICE_TIMEOUT"
    message = "Сервис отчётов не ответил вовремя"
