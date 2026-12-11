# 테마 규칙

파일: `core/theme/tokens.css`(값), `core/theme/base.css`(부품 모양). 기본 테마는 "종이 작전판": 연한 종이 초록 판, 검은 테두리 상자, 붉은 관문 상자, 번호 칩, 스윔레인.

## 한 의미에 한 색

| 의미 | 표현 | 토큰 |
|---|---|---|
| 상태 | 상자 **바탕색** (모양 9가지: dark, plain, cream, lav, green, gate, missing, na, unknown) | `--st-*`, `.lk-*` |
| 관문(결정·확인 필요) | **붉은색** — 상자 바탕, 또는 단계 아래 붉은 띠 | `--gate` |
| 강조(지금 여기) | 검은 바탕. 한 판에 1~2곳 | `.lk-dark` |
| 확인 | 실선 | `--line-sure` |
| 추정 | **점선** + "·추정" | `--line-guess`, `.guess` |
| 없음·아직 | 파선 | `--line-missing` |
| 실시간 | 초록 점 하나 | `--live` |

붉은색은 관문에만 쓴다. "없음"은 회색 파선이다.

## 판(plate)

모든 페이지가 같은 틀: 표지(작은 머리 + 큰 제목 + 메타 줄) → 차례 상자(묶음마다 하나) → 번호 판(`01`, `02`…), 묶음이 바뀌면 색 띠. 판 머리는 검은 알약 번호, 회색 종류, 굵은 제목, 아래 4px 검은 줄.

## 덮어쓰기

`pk.config.json`:

```json
"theme": {
  "tokens": { "--panel": "#eef3fb", "--gate": "#b3261e", "--font": "\"Noto Sans KR\", sans-serif" },
  "mermaid": { "background": "#eef3fb" }
}
```

`tokens` 는 `:root` 변수를 그대로 덮는다. `mermaid` 는 Mermaid 테마 변수(`core/render/mermaid_theme.py` 의 THEME_VARIABLES)를 덮는다. 상태별 Mermaid 색(classDef)은 모양 이름 기준이라 `LOOKS` 를 바꾸지 않는 한 tokens 와 따로 논다 — 색을 크게 바꾸면 두 곳을 함께 본다.

## 부품

`core/components/`: `util`(공통), `srctag`(출처 꼬리표), `card`(카드·판 틀·접기·말풍선), `legend`, `swimlane`(+화살표), `layermap`(층 지도), `diagram`(Mermaid), `stages`(단계 띠·표), `blocks`(table·cards·compare·list·timeline·gates·note·columns), `live`(실시간 칸), `runtime`(페이지 조립·데이터 다시 읽기·넘침 자체 검사).
