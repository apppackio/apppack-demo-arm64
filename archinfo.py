"""Runtime architecture details shared by the web, release and worker processes."""

import os
import platform
import sys

import numpy
import psycopg

ALIASES = {
    "arm64": "aarch64",
    "aarch64": "aarch64",
    "x86_64": "x86_64",
    "amd64": "x86_64",
}


def normalize(arch: str) -> str:
    """Map arm64/amd64 style names to platform.machine() style names."""
    return ALIASES.get(arch.strip().lower(), arch.strip().lower())


def check_expected_arch() -> None:
    """Raise if EXPECTED_ARCH is set and differs from platform.machine()."""
    expected = os.environ.get("EXPECTED_ARCH", "").strip()
    if expected and normalize(expected) != normalize(platform.machine()):
        raise RuntimeError(
            f"EXPECTED_ARCH={expected} but running on {platform.machine()}"
        )


def build_system() -> str:
    """Best guess at the build system, from files only one of them leaves behind."""
    if os.path.exists("/layers"):
        return "buildpack"
    if os.path.exists("/.dockerenv") or os.path.exists("/Dockerfile"):
        return "dockerfile"
    return "unknown"


def info() -> dict[str, str]:
    """Return architecture details, importing the native packages to prove they load."""
    return {
        "machine": platform.machine(),
        "system": platform.system(),
        "python": platform.python_version(),
        "build_system": build_system(),
        "psycopg": psycopg.__version__,
        "libpq": str(psycopg.pq.version()),
        "psycopg_impl": psycopg.pq.__impl__,
        "numpy": numpy.__version__,
        # A real compiled call: fails if the wrong-arch wheel was installed.
        "numpy_check": str(int(numpy.arange(10, dtype=numpy.int64).sum())),
    }
