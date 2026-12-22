# Личная коллекция настольных игр

Backend-приложение на FastAPI и MongoDB. В проекте два сервиса: `main` (веб-интерфейс и CRUD API) и `report` (аналитика). Общие перечисления и Pydantic-схемы находятся в workspace-пакете `shared`, который импортируется как `shard`.

## Запуск

Требуется Docker с поддержкой Docker Compose. Переменные окружения по умолчанию уже заданы в `docker-compose.yml` — создавать `.env` или копировать файлы конфигурации не нужно.

```bash
docker compose up --build
```

- UI и Main Swagger: http://localhost:8000/ и http://localhost:8000/docs
- Report Swagger: http://localhost:8001/docs
- Main health: http://localhost:8000/api/health
- Report health: http://localhost:8001/health

## Демонстрационные данные

После запуска в отдельном терминале:

```bash
docker compose exec main uv run --no-sync python -m main.seed
```

Команда безопасна для повторного запуска: существующие игры с такими названиями не дублируются.

## Основные API

- `GET /api/games` — список, поиск `q`, фильтры `players`, `max_duration`, `difficulty`, пагинация `limit`, `offset`.
- `POST /api/games` — создать игру.
- `GET /api/games/{id}` — получить игру.
- `PATCH /api/games/{id}` — частично изменить игру.
- `DELETE /api/games/{id}` — удалить игру.
- `GET /reports/difficulty` — получение отчёта через Main service; Main передаёт исходные данные Report service методом `POST`.
- `POST /api/reports/difficulty` (Report service) — расчёт статистики по играм из тела запроса.
- `GET /internal/games/report-source` — внутренний endpoint Main service, используемый для передачи исходных данных сервису отчётов.

## Workspace и локальная разработка

В корне находится `pyproject.toml` с uv workspace (`shared`, `main`, `report`). Для обновления lock-файла:

```bash
uv lock
```

Для синхронизации окружения:

```bash
uv sync
```
