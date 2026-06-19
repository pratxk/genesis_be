# syntax=docker/dockerfile:1
# ---- Genesis backend with uv (fast installs, slim image) ----
# Built for Hugging Face Spaces (Docker SDK) -> must listen on PORT 7860.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=7860
WORKDIR /app

# 1) Deps first (cached layer). uv.lock is optional (the * glob tolerates absence).
COPY pyproject.toml uv.lock* ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev --frozen

# 2) App code (changes here don't bust the deps layer above).
COPY app ./app

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
