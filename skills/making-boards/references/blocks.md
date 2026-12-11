# 블록 종류와 고르는 법

판 설계(pk-designer)는 "읽는 사람이 이 판을 보고 답해야 할 질문"에서 시작해 블록을 고른다. 그림이 질문에 답하지 않으면 넣지 않는다.

| 질문 | 블록 | 층 |
|---|---|---|
| 전체가 어떻게 생겼나, 누가 쓰고 누가 만드나 | `layer-map` | L0 |
| 누가(어느 트랙이) 어느 단계에 있나, 어디서 막혔나 | `swimlane` | L1 |
| 한 건이 처음부터 끝까지 어떤 단계를 지나나, 어디까지 만들어졌나 | `stages` | L2 |
| 무엇과 무엇이 어떻게 이어지나 | `flow` | L2·L3 |
| 누가 누구에게 어떤 순서로 말하나 | `sequence` | L3 |
| 한 대상의 상태가 어떻게 바뀌나 | `state` | L3 |
| 무엇을 저장하나 | `erd` | L3 |
| 그림 여러 장을 꼬리표로 묶어 | `diagrams` | L3 |
| 언제 무엇이 있었나 | `timeline` | 기록 |
| 정해야 할 것·정해진 것 | `gates` | 관문 |
| 항목이 많고 칸이 같다 | `table` | L3 |
| 원칙·발견 몇 개 | `cards` | L3 |
| 두세 가지를 나란히 맞춰 보기(우리 vs 남, 계획 vs 코드) | `compare` | L3 |
| 다음 할 일, 짧은 목록 | `list` | – |
| 상태 견본 | `legend` | – |
| 한 줄 쪽지 | `note` | – |
| 작은 블록 둘을 나란히 | `columns` | – |
| 바깥 주소에서 받아 덮어 보여 줄 값(선택) | `live` | – |

## 블록별 칸

### layer-map
`floors[]` — 층마다 `title`(가운데 판), `heading`(층 이름 띠), `left`/`right`(`{name, sub, out, in}` 양옆 사람과 오가는 것), `top`/`bottom`(덩어리 패널 `{label, range, rows:[{actor, who, cards[]}], docs[]}`), `steps`(`{label, axis, items:[{title, state, sub, gate}]}` 가운데 흐름 띠, `gate:true` 면 붉은 띠), `columns`(`[{label, tone, items[]}]` 두 갈래 칸)+`hand`(갈래 사이 글), `chips`(`{label, items[]}`), `links`(`{label, items:[{from,to,text}]}` 이 층 위에 붙는 층 사이 연결 쪽지), `note`, `src`, `tone`, `core:false`(가운데 판 안에 위·아래 덩어리 이름 상자를 그리지 않음). 맨 위에 `scope` 한 줄.
패널의 카드는 **설계자가 고른 것만**(보통 지금·관문 1~3개). 전부 넣지 않는다.

### swimlane
`stages[]`(없으면 `vocab.stages`), `lanes[]`(`{name, who, link, cards[]}`; 카드에 `stage` 필수). 같은 줄 카드는 순서대로 화살표로 잇는다(`side:true` 제외). `legend`(상태 목록, false 면 숨김), `arrows:false`.

### stages
`items[]`(`{n, name, state, cells:{열키: 글}, gates:[관문 번호], next, src}`), `columns[]`(`{key, label}` 표의 가운데 열), `count_note`(셈 뒤에 붙는 한 줄), `table:false`(띠만). 단계 앵커는 `#블록id-s번호`.

### flow / sequence / state / erd
`src`(Mermaid 원문), `note`, `tag`(예: "확인", "설계 초안" — 초안·추정이면 점선 꼬리표), `wide`(가로로 넓은 그림, 작은 화면에서 스크롤).

### diagrams
`items[]`(`{id, title, tag, note, src, wide}`) — 위에 꼬리표 줄, 그림마다 상자. 앵커 `#d-id`.

### timeline
`items[]`(`{date, title, text, state, src}`).

### table
`columns[]`(`{key, label, look}`; look: `state` 상태 상자, `yn` 있음/없음 칠, `id` 번호 상자, `src` 출처 꼬리표, `bold`, `muted`), `rows[]`(행마다 `note` 를 주면 말풍선), `fold:true`(+`fold_title`) 접어 두기.

### cards
`items[]`(`{title, text, src, state, tag, confidence}`). `state` 를 주면 카드 바탕이 그 상태 모양이 된다(예: `gate` 는 붉은 카드).

### compare
`columns[]`(머리 열 이름 + 비교 열 이름들), `rows[]`(`{head, sub, cells[], tones[]}`).

### gates
`open`(질문 목록 또는 번호 목록, 없으면 `registry.questions`), `decided`(없으면 `registry.decisions`), `open_title`, `decided_title`. `urgent:true` 질문은 붉은 번호.

### list / legend / note / columns / live
- `list`: `items[]`(글 또는 `{text, sub, src}`), `ordered`.
- `legend`: `states[]`.
- `note`: `text`, `tone`.
- `columns`: `blocks[]` (안의 블록은 판 머리 없이 작은 제목).
- `live`: `url`(같은 출처 상대 경로 권장), `interval`, `list`(JSON 안 목록 경로), `fields`(`{title, sub, at}`), `basis`(`{field, value, label}` — 첫 항목의 값이 이 판의 기준값과 다르면 "아직 반영 전"을 띄운다), `updated`(갱신 시각 경로). 못 받으면 정적 판만 보인다.

## 고르는 요령

- 한 판에 그림 하나. 그림 하나가 질문 하나에 답한다.
- L0 은 한 장. 상자 9개를 넘으면 묶는다.
- 사람이 많으면 L1 행을 사람 대신 **트랙**으로. 사람 이름은 `who` 에.
- 코드가 있는 프로젝트: L2 `stages` 의 열을 "계획 / 코드"로 두면 빈 곳이 바로 보인다.
- 코드가 없는 프로젝트(조사·기획): `swimlane` 단계를 "조사/정리/결정/공유"처럼 바꾸고 `stages` 대신 `timeline`·`gates` 를 쓴다.
- 확인하지 못한 것은 그려도 되지만 `confidence:"추정"` 으로 점선.
