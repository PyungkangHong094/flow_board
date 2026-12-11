# 데이터 규격 v1 (board.json)

규격 파일: `core/schema/board.schema.json`. 기본 낱말: `core/schema/vocab.default.json`.

## 맨 위

```json
{
  "project": { "name": "…", "tagline": "…", "eyebrow": "…", "period": { "start": "YYYY-MM-DD", "end": "YYYY-MM-DD" }, "version": "…" },
  "registry": { "questions": [ … ], "decisions": [ … ] },
  "pages": [ { "id": "index", "title": "…", "groups": […], "links": […], "blocks": [ … ] } ]
}
```

- `registry.questions`: 미결정·관문. `{id:"Q-1", title, draft, src, urgent, private}`. 블록이 번호로 가리킨다(`stages.items[].gates`, `gates.open`). `private:true` 는 공개 페이지에서 빠진다.
- `registry.decisions`: 정해진 것. `{id, title, state, date, src}`.
- `pages[]`: 페이지 한 장 = 블록 목록. `id`(파일 이름이 된다. `index` → `index.html`), `public`(기본 true), `groups`(차례 묶음 `{id, name, sub, tone:a|b|c}`), `links`(차례에 붙는 다른 페이지 링크).

## 블록 공통 칸

| 칸 | 뜻 |
|---|---|
| `type` | 블록 종류 (`references/blocks.md`) |
| `id` | 앵커. 다른 판·카드의 `next` 가 `#id` 로 가리킨다 |
| `group` | 차례 묶음 id |
| `kind`, `title` | 판 머리(회색 종류 + 굵은 제목) |
| `lead`, `caption` | 판 위 설명 한 줄, 판 아래 읽는 법 |
| `layer` | `L0`~`L3` (한도 검사에 쓴다) |
| `public` | false 면 공개 페이지에서 빠진다 |
| `plate` | false 면 판 머리 없이 붙는다 |

## 카드 공통 칸

| 칸 | 필수 | 뜻 |
|---|---|---|
| `title` | 예 | 18자 이하 권장 |
| `state` | 권장 | 상태 낱말(아래) |
| `who` | 선택 | 담당 |
| `src` | 권장 | 출처(아래) |
| `confidence` | 선택 | `확인` 또는 `추정`. 추정은 점선 |
| `next` | 선택 | 아래 층 링크 `#블록id`, `page.html#블록id` |
| `note`, `date`, `by`, `link`, `stage`, `side` | 선택 | 설명(2줄), 날짜, 말한 사람, 바로가기, 열 번호(0부터), 화살표 제외 |

출처가 없고 `confidence:"추정"` 도 없으면 check 가 경고한다.

## 출처

자유 글, 링크 주소, `{ "text": "…", "href": "…" }`, 또는 그 목록. 형식은 프로젝트마다 다르다. 어디서 다시 확인할 수 있는지가 드러나면 된다. 예:

- 기록 위치와 시각: `"회의 기록 03-04 [12:40]"`
- 대화·이슈 링크: `"https://…"` (링크 이름표는 호스트로 붙는다. `vocab.link_labels` 로 바꾼다)
- 코드: `"저장소 브랜치 커밋해시"`
- 문서 절: `{ "text": "기획 문서 2.3", "href": "https://…" }`

## 상태 낱말

기본값(바꿀 수 있다):

| 키 | 기본 이름표 | 모양 |
|---|---|---|
| `merged` | 본선에 합쳐짐 | 검은 바탕 |
| `verified` | 실제로 확인함 | 검은 바탕 |
| `code` | 만들어 둠 | 흰 바탕 실선 |
| `schema` | 뼈대만 | 연보라 |
| `none` | 없음 | 회색 파선 |
| `na` | 해당 없음 | 옅은 회색 |
| `unknown` | 미확인 | 점선 + ? |
| `part` | 일부만 | 크림 |
| `done` / `now` / `gate` / `todo` | 끝남 / 지금 여기 / 결정·확인 필요 / 아직 | 흰 / 검은 / 붉은 / 회색 파선 |

별칭: `partial→part`, `have→code`, `blocked→gate`, `wip→now`, `missing→none`.

`pk.config.json` 에서 바꾸기:

```json
"vocab": {
  "states": { "merged": { "label": "출시됨", "look": "dark" }, "review": { "label": "검토 중", "look": "cream" } },
  "state_alias": { "shipped": "merged" },
  "stages": ["발견", "정의", "개발", "전달"]
}
```

`look` 은 아홉 가지: `dark`, `plain`, `cream`, `lav`, `green`, `gate`, `missing`, `na`, `unknown`.

## Mermaid 그림의 역할 이름

색 규칙(classDef)은 데이터에 쓰지 않는다. 노드에 `:::이름` 또는 `class A,B 이름` 만 붙이면 엔진이 테마 색을 붙인다. 상태 낱말은 모두 쓸 수 있고, 그 밖에 `actor`/`person`/`user`(사람), `ext`/`external`/`sys`(바깥 시스템), `ai`/`auto`(자동), `human`/`manual`(사람 손), `guess`(추정). 표: `vocab.diagram_roles`. 이미 적힌 classDef 는 엔진이 지우고 테마 것으로 바꾼다(데이터 파일은 그대로).
