FROM ghcr.io/astral-sh/uv:0.13.14 AS uv

FROM python:3.14-alpine3.22 AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

FROM python:3.14-alpine3.22
ENV PATH=/app/.venv/bin:$PATH \
    PYTHONUNBUFFERED=1

# Create a custom user with UID 1001 and GID 1001
RUN addgroup --gid 1001 app && \
    adduser --disabled-password --home /app --ingroup app --uid 1001 app

USER app

WORKDIR /app

COPY --from=build --chown=app:app /app/.venv /app/.venv

EXPOSE 8000

ENTRYPOINT ["start"]
