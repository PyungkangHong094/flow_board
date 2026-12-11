---
description: 프로젝트 폴더를 돌아보고 판(작전판·흐름판)을 설계·생성·갱신한다. 인자 예 "새로 ./내프로젝트", "갱신", "생성만"
argument-hint: "[새로 <폴더> | 갱신 | 생성만]"
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep", "Bash", "Agent", "Skill"]
---

# /pk:board

**먼저 `pk:making-boards` 스킬을 불러 그 순서를 따른다.**

인자: `$ARGUMENTS`

- 비었거나 `갱신`: 작업 폴더(또는 위)의 `pk.config.json` 을 찾는다. 있으면 갱신(돌아보기 `--state` → 바뀐 갈래만 수집 → 설계서가 여전히 맞는지 → 바꿀 칸 목록 제시 → 데이터만 고침 → 생성 → 검사). 없으면 새로 만들지 묻는다.
- `새로 <폴더>`: 그 폴더를 대상으로 처음부터(돌아보기 → 수집관 병렬 → 설계관 → 설계 요약을 사용자에게 보이고 확인 → `pk init` 뼈대 → 데이터 → 생성 → 검사). 대상 폴더를 고치면 안 되는 경우(읽기 전용 저장소 등)는 `pk.config.json`·`board.json` 을 다른 폴더에 두고 `data`·`out` 경로로 잇는다.
- `생성만`: 데이터는 건드리지 않고 `python3 ${CLAUDE_PLUGIN_ROOT}/core/pk.py render` 후 검사.

배포는 `pk.config.json` 의 `deploy.command` 가 있을 때만, 공개 페이지가 바뀌면 사용자에게 먼저 묻고 한다.

끝에 보고: 페이지 경로, 판 목록, 검사 결과, 찍은 화면 경로, 추정으로 남은 칸, 사용자가 정할 것.
