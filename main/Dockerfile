FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
COPY main/pyproject.toml ./main/pyproject.toml
COPY report/pyproject.toml ./report/pyproject.toml
COPY shared/pyproject.toml ./shared/pyproject.toml
COPY shared/README.md ./shared/README.md

COPY shared/src ./shared/src

RUN uv sync --frozen --package main --no-install-project

COPY main ./main

WORKDIR /app/main

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
