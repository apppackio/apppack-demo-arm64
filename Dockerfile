FROM python:3.13-slim

# AppPack needs procps (pgrep) in the final image
RUN apt-get update && apt-get install -y --no-install-recommends procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1

# AppPack runs the [services.*] commands from apppack.toml; this is for local runs
CMD gunicorn --access-logfile - --bind 0.0.0.0:${PORT:-8000} --forwarded-allow-ips '*' app:app
