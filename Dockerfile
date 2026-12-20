FROM python:3.13-slim

# AppPack needs procps (pgrep) in the final image
RUN apt-get update && apt-get install -y --no-install-recommends procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Install dependencies first so this layer is cached until the lockfile changes
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-dev --no-install-project

COPY . .
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

# AppPack runs the [services.*] commands from apppack.toml; this is for local runs
CMD gunicorn --access-logfile - --bind 0.0.0.0:${PORT:-8000} --forwarded-allow-ips '*' app:app
