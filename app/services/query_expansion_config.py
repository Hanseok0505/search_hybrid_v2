"""YAML 기반 룰 쿼리 확장 (D:\\search-gpt query_expansion 참고)."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from app.core.config import settings


# 캐시 키는 path (해시 가능); 반환은 (trigger, add_tuple) 튜플들로 해시 가능하게
@lru_cache(maxsize=4)
def _cached_rules(path: str) -> tuple[tuple[str, tuple[str, ...]], ...]:
    if not yaml or not path or not os.path.isfile(path):
        return ()
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        rules = cfg.get("rules")
        raw = list(rules) if isinstance(rules, list) else []
        out: list[tuple[str, tuple[str, ...]]] = []
        for r in raw:
            if not isinstance(r, dict) or not r.get("trigger"):
                continue
            add_list = r.get("add") or []
            add_tuple = tuple(str(x).strip() for x in add_list if str(x).strip())
            out.append((str(r.get("trigger", "")).strip(), add_tuple))
        return tuple(out)
    except Exception:
        return ()


def get_expansion_rules() -> list[dict[str, Any]]:
    """설정 경로의 YAML에서 rules 목록 반환 (캐시)."""
    path = (getattr(settings, "query_expansion_path", None) or "config/query_expansion.yaml").strip()
    path = path if os.path.isabs(path) else str(Path.cwd() / path)
    raw = _cached_rules(path)
    return [{"trigger": t, "add": list(a)} for t, a in raw]


def expand_query_with_rules(query: str, max_added: Optional[int] = None) -> str:
    """룰 기반 확장: trigger가 쿼리에 있으면 add 용어를 뒤에 추가. 기존 expand_construction_query와 병행 사용."""
    query = (query or "").strip()
    if not query:
        return query
    if not getattr(settings, "query_expansion_enabled", True):
        return query

    rules = get_expansion_rules()
    if not rules:
        return query

    max_added = max_added if max_added is not None else getattr(settings, "query_expansion_max_added", 6)
    low = query.lower()
    added: list[str] = []
    for r in rules:
        trig = (r.get("trigger") or "").strip()
        if not trig:
            continue
        if trig.lower() in low or trig in query:
            for t in r.get("add") or []:
                t = str(t).strip()
                if not t or t.lower() in low:
                    continue
                added.append(t)
                if len(added) >= max_added:
                    break
        if len(added) >= max_added:
            break

    seen: set[str] = set()
    uniq: list[str] = []
    for t in added:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    if not uniq:
        return query
    return query + " " + " ".join(uniq)
