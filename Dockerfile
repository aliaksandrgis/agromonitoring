FROM python:3.12-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /usr/local/bin/uv

WORKDIR /app
# Используем Python из образа и добавляем команды окружения uv в PATH.
ENV UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:${PATH}"

COPY pyproject.toml uv.lock README.md ./
COPY src/ src/
# Устанавливаем пакет и зависимости для тестов по uv.lock.
RUN uv sync --locked --no-editable

COPY tests/ tests/
CMD ["agromonitoring", "--help"]
