# syntax=docker/dockerfile:1.7

FROM ghcr.io/astral-sh/uv:0.12.2 AS uv

FROM python:3.13-slim AS builder

COPY --from=uv /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=0 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# This app uses native Streamlit charts and ECharts, not maps, images or Altair.
RUN rm -rf /app/.venv/lib/python3.13/site-packages/pydeck \
           /app/.venv/lib/python3.13/site-packages/PIL \
           /app/.venv/lib/python3.13/site-packages/pillow.libs \
           /app/.venv/lib/python3.13/site-packages/altair

FROM python:3.13-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/app \
    PATH="/app/.venv/bin:$PATH" \
    DESERCION_STORAGE_DIR=/app/storage \
    DESERCION_DB_PATH=/app/storage/app.db

RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid 10001 --create-home --home-dir /app appuser

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY --chown=appuser:appuser streamlit_app.py ./
COPY --chown=appuser:appuser app_pages ./app_pages
COPY --chown=appuser:appuser desercion ./desercion
COPY --chown=appuser:appuser artifacts ./artifacts
COPY --chown=appuser:appuser data ./data
COPY --chown=appuser:appuser .streamlit ./.streamlit

RUN mkdir -p /app/storage /app/.cache \
    && chown appuser:appuser /app \
    && chown -R appuser:appuser /app/storage /app/.cache

USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"

CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]