# config

이 디렉터리의 YAML은 **참고/확장용** 샘플입니다. 현재 앱은 `app/core/config.py`(환경 변수)로 동작합니다.

- **ranking_profiles.yaml** – 랭킹 부스트 프로파일(A/B) 및 프로젝트별 오버라이드 예시
- **query_expansion.yaml** – 트리거 → 추가 용어 룰 (쿼리 확장)

전체 정책·ABAC·소프트링크 등은 **D:\search-gpt**의 `config/`를 참고하세요.

- `D:\search-gpt\config\ranking_profiles.yaml` – 전체 프로파일
- `D:\search-gpt\config\query_expansion.yaml` – 전체 확장 룰
- `D:\search-gpt\config\softlink_policy.yaml` – 소프트링크 SLA/자동승인
- `D:\search-gpt\config\abac_rules.yaml`, `extraction_policy.yaml` 등
