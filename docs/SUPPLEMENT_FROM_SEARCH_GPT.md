# D:\search-gpt 참고 보완 사항

이 프로젝트(Search_codex_gpt)를 메인으로 하되, **D:\search-gpt**에서 참고·도입한 항목과 추가로 참고할 수 있는 기능을 정리합니다.

## 이미 반영한 항목

| 항목 | 설명 | 위치 |
|------|------|------|
| **/healthz, /readyz** | Kubernetes 스타일 liveness/readiness. `/readyz`는 ES/Milvus/Neo4j/Redis 상태 반환 | `app/api/routes/healthz.py`, `app/main.py` |
| **/metrics** | Prometheus 스크래핑용 (api_requests_total, api_request_latency_seconds, deps_ok) | `app/api/metrics.py`, `app/api/routes/healthz.py` |
| **JSON 로깅 미들웨어** | 요청별 path, status, latency_ms, req_id, trace_id 한 줄 로깅 | `app/api/logging_mw.py`. `JSON_LOGGING=true` 시 활성화 |
| **Request ID / Trace ID** | 모든 요청에 req_id·trace_id 설정 및 응답 헤더 X-Request-Id, X-Trace-Id | `app/api/request_id_metrics_mw.py` |
| **YAML 쿼리 확장** | `config/query_expansion.yaml` 룰 적용 (trigger → add 용어). ES 검색 쿼리에 반영 | `app/services/query_expansion_config.py`, `app/clients/elasticsearch_client.py` |
| **랭킹 프로파일** | `config/ranking_profiles.yaml`의 source_weights로 RRF 가중치(elastic/vector/graph/local) 적용. `RANKING_PROFILE=A|B` | `app/services/ranking_profile.py`, `app/services/hybrid_search_service.py` |
| **config 샘플** | 랭킹 프로파일·쿼리 확장 YAML (실제 로드됨) | `config/ranking_profiles.yaml`, `config/query_expansion.yaml`, `config/README.md` |
| **번호 스크립트** | `run_00_setup.py`(사전 점검), `run_20_api.py`(uvicorn 기동) | `scripts/run_00_setup.py`, `scripts/run_20_api.py` |
| **get_container 공통화** | 요청 스코프 Container를 의존성으로 공유 | `app/dependencies.get_container` |

## D:\search-gpt에서 추가로 참고할 수 있는 기능

- **LangGraph 에이전트**: Planner(의도/질문강화/쿼리확장) → Retrieval → Rerank → Answer 파이프라인. `/chat` 스타일 API 확장 시 참고.
- **Redis Outbox**: 스트림 기반 비동기 처리, Dead-letter, Consumer Group. 대량 인제스트 스케일 시 참고.
- **소프트링크 워크플로**: LLM 후보 링크 → 관리자 승인 → 하드 링크 승격, SLA, evidence span. 문서–엔티티 연결 운영 시 참고.
- **ABAC/보안**: JWT·부서/프로젝트 스코프, deny 용어, 보안등급 필터. 멀티테넌트/권한 도입 시 참고.
- **프로젝트별 YAML 오버라이드**: `config/projects/{PROJECT_ID}/*.yaml` 패턴. 멀티프로젝트 정책 시 참고.

## 정책/설정 파일 참고 경로 (D:\search-gpt)

- `config/ranking_profiles.yaml` – 랭킹 프로파일·오버라이드
- `config/query_expansion.yaml`, `query_expansion_auto.yaml` – 쿼리 확장
- `config/softlink_policy.yaml` – 소프트링크 SLA·자동승인
- `config/extraction_policy.yaml` – Tika vs Upstage DP 추출 정책
- `config/abac_rules.yaml`, `department_rules.yaml`, `project_rules.yaml` – ACL/ABAC

위 경로들은 현재 앱에서 직접 로드하지 않으며, 확장 시 구조·필드 참고용으로 사용하면 됩니다.
