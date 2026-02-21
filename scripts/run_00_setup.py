#!/usr/bin/env python3
"""인덱스/의존성 사전 점검 (D:\\search-gpt run_00_setup_all 참고). check_runtime 로직 실행."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from scripts.check_runtime import parse_args, run


def main() -> None:
    args = parse_args()
    project_root = Path(args.project_root or ".").resolve()
    if project_root == Path(".").resolve():
        project_root = _root
    exit_code = asyncio.run(
        run(
            project_root=project_root,
            api_base=args.api_base,
            strict=args.strict,
            skip_compose=args.skip_compose,
            skip_ports=args.skip_ports,
        )
    )
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
