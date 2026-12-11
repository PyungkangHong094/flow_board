# pk — 프로젝트를 판으로

어떤 도메인·어떤 프로젝트든, 에이전트가 폴더를 돌아보고 **무엇을 어떻게 그릴지** 스스로 정해 작전판(현황판)과 흐름판 HTML을 만들고, 검사하고, 다음에 부르면 바뀐 것만 갱신하는 Claude Code 플러그인.

원칙: **플러그인은 엔진과 규칙, 데이터는 프로젝트에.** 프로젝트에는 세 파일만 둔다.

| 파일 | 누가 쓰나 | 뜻 |
|---|---|---|
| `pk.config.json` | 처음 한 번 | 데이터·출력 경로, 낱말(상태·단계 이름), 테마 덮어쓰기, 비공개 칸, 공개 관문 허용 목록, 배포(선택) |
| `pk.plan.md` | pk-designer | 판 설계서: 읽는 사람과 질문, 층과 블록, 페이지와 링크 |
| `board.json` | pk-designer / 갱신 | 판 데이터: 페이지 = 블록 목록 |

HTML과 `*.data.js` 는 생성물이다. 손으로 고치지 않는다.

## 설치

```
/plugin marketplace add <이 저장소의 GitHub 주소 또는 로컬 경로>
/plugin install pk@pk
```

필요한 것: `python3`(표준 라이브러리만), 화면 검사에는 Google Chrome 또는 Chromium(`PK_CHROME` 환경변수로 경로 지정 가능). 그림은 Mermaid(CDN), 글꼴은 Pretendard(CDN)를 페이지가 불러온다.

## 쓰는 법

```
/pk:board 새로 ./내프로젝트     # 돌아보기 → 수집 → 설계(사용자 확인) → 데이터 → 생성 → 검사
/pk:board 갱신                  # 지난번과 바뀐 것만 다시 모아 고침
/pk:check                       # 규격 → 공개 관문 → 화면 1440·390·넘침 → 사실 대조
```

흐름:

1. **돌아보기** — `pk.py scan` 으로 저장소·커밋·문서·날짜 붙은 기록을 목록으로. 갈래마다 `pk-collector` 를 병렬로 띄워 "사실 + 출처 + 확인/추정"으로 모은다(읽기만).
2. **설계** — `pk-designer` 가 질문에서 시작해 층(L0 전체 / L1 트랙×단계 / L2 흐름 / L3 세부)과 블록 종류(층 지도, 스윔레인, 단계, 흐름도, 시퀀스, 상태도, ERD, 타임라인, 표, 카드, 범례…), 페이지 수와 링크를 정해 `pk.plan.md` 로 남기고 사용자에게 짧게 보인다.
3. **데이터** — 설계대로 `board.json`. 카드마다 상태·출처·확인/추정.
4. **생성** — `pk.py render`.
5. **검사** — `pk.py check`. 실패하면 고치고 다시. `pk-checker` 가 사실 대조.
6. **갱신** — `pk.py scan --state` 가 새 커밋·새 파일을 알려 주면 그 갈래만.

명령줄로 직접:

```
python3 core/pk.py init   ./내프로젝트
python3 core/pk.py scan   ./내프로젝트 --state ./내프로젝트/.pk/scan-state.json
python3 core/pk.py lint   board.json --config pk.config.json
python3 core/pk.py render --config pk.config.json
python3 core/pk.py gate   --config pk.config.json
python3 core/pk.py shot   pk-out
python3 core/pk.py check  --config pk.config.json
```

예시: `templates/board.example.json` + `templates/pk.config.example.json` (가상의 "도서 대출 서비스", 블록 종류를 한 번씩 씀).

## 규격 요약

- 페이지 = 블록 목록. 블록: `layer-map`, `swimlane`, `stages`, `flow`, `sequence`, `state`, `erd`, `diagrams`, `timeline`, `table`, `cards`, `compare`, `list`, `gates`, `legend`, `note`, `columns`, `live`(선택).
- 카드 공통 칸: `title`, `state`, `who`, `src`, `confidence`(확인/추정), `next`(아래 층 링크).
- 상태 낱말(기본 7단계 `merged/verified/code/schema/none/na/unknown` + `part` + 작업 상태 `done/now/gate/todo`)과 단계 이름은 **기본값**이고 `pk.config.json` 의 `vocab` 으로 바꾼다.
- 출처는 자유 글 + 선택 링크.
- Mermaid 그림에는 역할 이름만 쓰고, 색은 엔진이 테마에 맞춰 붙인다.

자세히: `skills/making-boards/references/` 의 `spec.md`, `blocks.md`, `layers.md`, `theme.md`, `public-gate.md`.

## 검사와 공개 관문

- 규격 오류는 생성을 막는다. 층·글자 한도, 출처 없는 카드, 모르는 상태 낱말, 끊긴 링크는 **경고**.
- 화면: 헤드리스 크롬으로 1440·390 폭 전체 화면을 찍고, 페이지 안 스크립트가 상자 넘침·페이지 가로 넘침·끊긴 앵커·그림 오류를 적어 둔 것을 `--dump-dom` 으로 읽는다(외부 패키지 없음).
- 공개 관문: 공개 페이지 데이터에 이메일·전화번호·토큰·키·비밀값 대입·서버 주소·IP·비공개 칸이 있으면 막는다. 훅(`hooks/hooks.json`, PreToolUse)이 `pk.config.json` 의 배포 명령 직전에 자동으로 돌린다. 설정에 배포가 없으면 아무것도 하지 않는다.

## 폴더

```
.claude-plugin/   plugin.json, marketplace.json
skills/making-boards/   SKILL.md + references/
agents/           pk-collector, pk-designer, pk-checker
commands/         board.md (/pk:board), check.md (/pk:check)
hooks/            hooks.json, public_gate.sh
core/schema/      board.schema.json, vocab.default.json
core/theme/       tokens.css, base.css
core/components/  util, srctag, card, legend, swimlane, layermap, diagram, stages, blocks, live, runtime
core/render/      render.py, config.py, mermaid_theme.py
core/check/       schema_check.py, public_gate.py, shot.py, hook_gate.py
core/collect/     scan.py
core/pk.py        명령 하나로 묶기
templates/        pk.config.*.json, board.*.json, pk.plan.md
```
