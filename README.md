# apppack-demo-arm64

A small Flask app for testing arm64 (Graviton) builds and deploys on [AppPack](https://apppack.io). It's the test target for the per-app `Architecture` parameter (`x86_64` | `arm64`) tracked in [apppack-backend#218](https://github.com/apppackio/apppack-backend/issues/218), with the CLI `--arch` flag in [apppack#358](https://github.com/apppackio/apppack/issues/358). The sibling app for x86_64 is [apppack-demo-python](https://github.com/apppackio/apppack-demo-python).

## What each piece proves

| Piece | What it shows |
| --- | --- |
| `GET /` | HTML page with `platform.machine()` (`aarch64` on Graviton, `x86_64` on Intel/AMD), Python version, and a guess at the build system |
| `GET /arch` | The same as JSON, for `curl` in a canary script |
| `psycopg[binary]`, `numpy` | Compiled wheels. The build fails if no wheel exists for the architecture, and `/arch` and the tests call into them, so a wrong-arch install fails loudly. Versions show up in `/arch` |
| Tests (`apppack.toml` `[test]`) | Run in the build container. If `EXPECTED_ARCH` is set they fail when it doesn't match `platform.machine()` (`arm64`/`aarch64` and `amd64`/`x86_64` are aliases). Unset means no assertion |
| `release` | Prints the architecture as one JSON line and exits 0. Fails if `EXPECTED_ARCH` is set and wrong |
| `worker` | Logs the architecture every 60s (`WORKER_INTERVAL` to change), so a non-web process on ARM is visible in `apppack logs` |

To make the tests and release check enforce the architecture, set `EXPECTED_ARCH=arm64` (or `x86_64`) in `[test] env` in `apppack.toml` for the build, and as a config variable (`apppack config set EXPECTED_ARCH=arm64`) for release and worker.

## Build systems

The default is buildpacks: `heroku/builder:24` with `heroku/python` and `heroku/procfile`. `heroku-22` images are amd64-only, so arm64 needs 24. Dependencies come from `pyproject.toml` and `uv.lock`, which the buildpack installs with uv. Python is pinned in `.python-version` (3.13), which is required for uv projects. Processes come from the `Procfile`.

A `Dockerfile` (`python:3.13-slim` plus uv, installing from `uv.lock`; both are multi-arch, so it builds natively on either architecture) is also included. AppPack only reads `apppack.toml`, so to switch, replace its contents with this and push:

```toml
[build]
system = "dockerfile"

[test]
command = "python -m unittest tests.py"

[deploy]
release_command = "python release.py"

[services.web]
command = "gunicorn --access-logfile - --bind 0.0.0.0:$PORT --forwarded-allow-ips '*' app:app"

[services.worker]
command = "python worker.py"
```

The `Procfile` is ignored for Dockerfile builds. See [Dockerfile builds](https://docs.apppack.io/how-to/apps/dockerfile-builds/) and [apppack.toml](https://docs.apppack.io/how-to/apps/apppack_toml/).

## Create an arm64 app

```bash
apppack create app arm64-demo --arch arm64 ...
```

The `--arch` flag is being added in apppack#358 and isn't released yet. Until then, set the app's `Architecture` stack parameter to `arm64` once apppack-backend#218 is merged. Then push to the repo, and check:

```bash
curl https://<app-url>/arch
apppack logs --prefix worker
apppack logs --prefix release
```

`machine` should be `aarch64`.

## Canary a build image or backend change

In the apppack-sandbox account, create an arm64 app from this repo, then start a build with the image under test:

```bash
aws codebuild start-build \
  --project-name <app codebuild project> \
  --image-override <image> \
  --source-version <ref>
```

When the pipeline finishes, `curl https://<app-url>/arch` and confirm `machine` is `aarch64` and the `psycopg`/`numpy` versions are present. Do the same with an x86_64 app (from this repo, or demo-python) to check nothing regressed.

## Local development

```bash
uv sync
uv run python -m unittest tests.py
EXPECTED_ARCH=arm64 uv run python -m unittest tests.py
uv run gunicorn --bind 0.0.0.0:8000 app:app
```

Docker, for either architecture:

```bash
docker buildx build --platform linux/arm64 --load -t demo-arm64 .
docker run --rm demo-arm64 python release.py
```
