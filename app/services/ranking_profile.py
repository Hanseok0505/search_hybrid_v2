"""YAML 랭킹 프로파일 로더 (D:\\search-gpt ranking_profile 참고). RRF source 가중치 등."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from app.core.config import settings


@lru_cache(maxsize=1)
def _load_config_cached(path: str) -> dict[str, Any]:
    if not yaml or not path or not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = yaml.safe_load(f) or {}
        return obj if isinstance(obj, dict) else {}
    except Exception:
        return {}


def get_ranking_profile_path() -> str:
    path = getattr(settings, "ranking_profile_config", None) or "config/ranking_profiles.yaml"
    path = path.strip()
    return path if os.path.isabs(path) else str(Path.cwd() / path)


def get_profile_params() -> dict[str, Any]:
    """현재 프로파일 이름(env)에 해당하는 파라미터 반환. source_weights 있으면 RRF에 사용."""
    path = get_ranking_profile_path()
    cfg = _load_config_cached(path)
    if not cfg:
        return {}

    profile_name = (os.getenv("RANKING_PROFILE") or "A").strip().upper() or "A"
    profiles = cfg.get("profiles") or {}
    base = dict(profiles.get(profile_name) or {})
    overrides = cfg.get("overrides") or {}
    global_ov = overrides.get("global") or {}
    if isinstance(global_ov, dict) and global_ov.get(profile_name):
        from copy import deepcopy
        base = deepcopy(base)
        _deep_update(base, global_ov.get(profile_name) or {})
    return base


def _deep_update(dst: dict, src: dict) -> None:
    for k, v in (src or {}).items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep_update(dst.setdefault(k, {}), v)
        else:
            dst[k] = v


def get_rrf_weights(
    has_elastic: bool,
    has_vector: bool,
    has_graph: bool,
    has_local: bool,
) -> dict[str, float]:
    """프로파일에서 source_weights가 있으면 사용, 없으면 settings 기본값."""
    params = get_profile_params()
    sw = params.get("source_weights")
    if isinstance(sw, dict):
        return {
            "elastic": float(sw.get("elastic", settings.weight_elastic)) if has_elastic else 0.0,
            "vector": float(sw.get("vector", settings.weight_vector)) if has_vector else 0.0,
            "graph": float(sw.get("graph", settings.weight_graph)) if has_graph else 0.0,
            "local": float(sw.get("local", settings.weight_local)) if has_local else 0.0,
        }
    return {
        "elastic": settings.weight_elastic if has_elastic else 0.0,
        "vector": settings.weight_vector if has_vector else 0.0,
        "graph": settings.weight_graph if has_graph else 0.0,
        "local": settings.weight_local if has_local else 0.0,
    }
