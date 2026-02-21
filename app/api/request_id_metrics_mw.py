"""요청마다 req_id/trace_id 설정, 응답 헤더 추가, Prometheus 요청 수/지연 기록."""
from __future__ import annotations

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.api import metrics


class RequestIdAndMetricsMiddleware(BaseHTTPMiddleware):
    """항상 req_id/trace_id 설정 및 X-Request-Id, X-Trace-Id 응답 헤더. Prometheus 사용 시 요청 수·지연 기록."""

    async def dispatch(self, request: Request, call_next) -> Response:
        req_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        trace_id = request.headers.get("x-trace-id") or req_id
        request.state.req_id = req_id
        request.state.trace_id = trace_id

        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start

        if getattr(response, "headers", None) is not None:
            response.headers["x-request-id"] = req_id
            response.headers["x-trace-id"] = trace_id

        if metrics.REQ_COUNT is not None:
            path = (request.scope.get("path") or request.url.path or "").strip() or "/"
            metrics.REQ_COUNT.labels(path=path, status=str(response.status_code)).inc()
        if metrics.REQ_LAT is not None:
            path = (request.scope.get("path") or request.url.path or "").strip() or "/"
            metrics.REQ_LAT.labels(path=path).observe(duration)

        return response
