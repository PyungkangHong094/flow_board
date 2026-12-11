---
description: 만든 판을 규격·공개 관문·화면(1440·390, 넘침)·사실 대조 순서로 검사한다
argument-hint: "[pk.config.json 경로] [--no-shot]"
allowed-tools: ["Read", "Glob", "Grep", "Bash", "Agent"]
---

# /pk:check

인자: `$ARGUMENTS`

1. 설정 파일을 정한다: 인자로 준 경로, 없으면 작업 폴더에서 위로 `pk.config.json`.
2. `python3 ${CLAUDE_PLUGIN_ROOT}/core/pk.py check --config <설정>` 를 돌린다(규격 → 생성 → 공개 관문 → 화면 찍기·넘침).
3. 찍은 이미지를 Read 로 열어 직접 본다(상자 잘림, 화살표, 390폭 가로 넘침, 그림 오류, 색 규칙).
4. 사실 대조가 필요하면 **pk-checker 에이전트**를 띄운다.
5. 보고: 결과(통과/고칠 것), 종류별 수, 고칠 칸 목록, 이미지 절대 경로. 데이터·HTML은 고치지 않는다(고치는 것은 `/pk:board`).
