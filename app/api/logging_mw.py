"""요청별 JSON 한 줄 로깅 미들웨어 (D:\\search-gpt JsonLoggingMiddleware 참고)."""
from __future__ import annotations

import json
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware


class JsonLoggingMiddleware(BaseHTTPMiddleware):
    """path, status, latency_ms, req_id, trace_id를 JSON 한 줄로 로깅."""

    async def dispatch(self, request, call_next):
        request.state.req_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.trace_id = request.headers.get("x-trace-id") or request.state.req_id
        start = time.time()
        resp = await call_next(request)
        print(
            json.dumps(
                {
                    "path": str(request.url.path),
                    "status": resp.status_code,
                    "latency_ms": int((time.time() - start) * 1000),
                    "req_id": request.state.req_id,
                    "trace_id": request.state.trace_id,
                },
                ensure_ascii=False,
            )
        )
        return resp
