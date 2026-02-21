"""Kubernetes-style health/readiness endpoints (D:\\search-gpt 참고)."""
from __future__ import annotations

import asyncio
from typing import Any, Dict

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.api import metrics
from app.dependencies import Container, get_container

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> Dict[str, str]:
    """Liveness: 서비스 프로세스 생존 여부 (의존성 없음)."""
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(container: Container = Depends(get_container)) -> Dict[str, Any]:
    """Readiness: ES/Milvus/Neo4j/Redis 연결 상태. 모두 정상이면 ok, 하나라도 실패면 degraded."""
    elastic, milvus, graph, redis = await asyncio.gather(
        container.elastic.health(),
        container.vector.health(),
        container.graph.health(),
        container.cache.health(),
    )
    checks = {"elastic": elastic, "milvus": milvus, "graph": graph, "redis": redis}
    metrics.update_deps_metrics(checks)
    ok = all(s in ("up", "disabled") for s in checks.values())
    return {"status": "ok" if ok else "degraded", "checks": checks}


@router.get("/metrics")
async def prometheus_metrics() -> Response:
    """Prometheus 스크래핑용 메트릭 (prometheus-client 설치 시)."""
    return Response(
        content=metrics.get_metrics_body(),
        media_type=metrics.get_metrics_content_type(),
    )
