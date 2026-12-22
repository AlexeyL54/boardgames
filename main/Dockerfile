FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
COPY shared/pyproject.toml shared/README.md
COPY main/pyproject.toml main/README.md
COPY report/pyproject.toml report/README.md
COPY shared/src ./shared/src
COPY report ./report

RUN uv sync --frozen --package main --no-install-project

COPY main ./main

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "main.main:app", "--host", "0.0.0.0", "--port", "8000"]
