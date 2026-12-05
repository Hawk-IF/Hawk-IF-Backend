FROM python:3.12.16-slim AS dependencies

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

COPY --parents api configs main.py commands alembic.ini ./


FROM python:3.12.16-slim AS runtime

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

RUN groupadd -g 10001 hawkif && \
    useradd -u 10001 -g hawkif -m hawkif

WORKDIR /app

COPY --from=dependencies --chown=hawkif:hawkif /app /app

COPY --chown=hawkif:hawkif --chmod=755 ./docker/entrypoint.sh ./entrypoint.sh

USER hawkif:hawkif

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
