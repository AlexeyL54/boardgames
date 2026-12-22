FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
COPY shared/pyproject.toml shared/README.md
COPY main/pyproject.toml main/README.md
COPY report/pyproject.toml report/README.md
COPY shared/src ./shared/src
COPY main ./main

RUN uv sync --frozen --package report --no-install-project

COPY report ./report

WORKDIR /app/report


EXPOSE 8001
CMD ["uv", "run", "--no-sync", "uvicorn", "report.main:app", "--host", "0.0.0.0", "--port", "8001"]
