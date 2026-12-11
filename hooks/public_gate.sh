#!/bin/bash
# pk 공개 관문 훅: Bash 명령이 pk.config.json 의 배포 명령이면, 실행 전에 공개 관문을 돌린다.
# 막을 것이 있으면 종료 코드 2(명령 차단)와 한국어 안내를 낸다. python3 가 없으면 막지 않고 지나간다.
command -v python3 >/dev/null 2>&1 || exit 0
exec python3 "$(dirname "$0")/../core/check/hook_gate.py"
