"""Prometheus 메트릭 (D:\\search-gpt 스타일). 요청 수/지연, 의존성 상태."""
from __future__ import annotations

from typing import Any

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
except ImportError:
    generate_latest = None  # type: ignore
    CONTENT_TYPE_LATEST = "text/plain"
    Counter = None  # type: ignore
    Histogram = None  # type: ignore
    Gauge = None  # type: ignore

REQ_COUNT: Any = None
REQ_LAT: Any = None
DEP_OK: Any = None

if Counter is not None:
    REQ_COUNT = Counter("api_requests_total", "Total API requests", ["path", "status"])
    REQ_LAT = Histogram("api_request_latency_seconds", "Request latency", ["path"])
if Gauge is not None:
    DEP_OK = Gauge("deps_ok", "Dependency health", ["dep"])


def update_deps_metrics(checks: dict[str, str]) -> None:
    """readyz에서 계산한 checks로 deps_ok 게이지 갱신."""
    if DEP_OK is None or not checks:
        return
    for dep, status in checks.items():
        try:
            DEP_OK.labels(dep).set(1 if status in ("up", "disabled") else 0)
        except Exception:
            pass


def get_metrics_content_type() -> str:
    return CONTENT_TYPE_LATEST if CONTENT_TYPE_LATEST else "text/plain; charset=utf-8"


def get_metrics_body() -> bytes:
    if generate_latest is None:
        return b""
    return generate_latest()
