# 공개 관문 · 비공개 · 배포

## 무엇이 공개로 나가나

생성기는 페이지마다 데이터 파일(`<id>.data.js`)을 따로 만든다. 공개 페이지의 데이터에서는
- `public:false` 블록과 `private:true` 질문을 뺀다.
- `private.keys`(기본 `people`, `tasks`, `feed`, `author`, `email`, `phone`) 이름의 칸을 깊이 상관없이 지운다.

비공개 페이지(`public:false` 또는 `private.pages`)는 `--include-private` 를 줄 때만 만든다.

## 공개 관문이 막는 것

`core/check/public_gate.py`. 공개 페이지의 데이터 파일을 본다.

| 규칙 | 예 |
|---|---|
| 이메일 | `이름@도메인` (허용: `public_gate.allow_emails`, 허용 호스트의 주소) |
| 전화번호 | `010-…`, `+82 …`, `02-…` |
| 토큰·키 | `sk-`, `sk-ant-`, `ghp_`, `github_pat_`, `glpat-`, `xox?-`, `AKIA…`, JWT(`eyJ….…`), `sb_secret_` |
| 개인 키 | `-----BEGIN … PRIVATE KEY-----` |
| 비밀값 대입 | `password=`, `token:`, `api_key=` … |
| 서버 주소 | IP, `localhost:포트`, 배포·DB 호스팅 주소(`*.railway.app`, `*.supabase.co`, `*.vercel.app`, `*.run.app` …), DB 접속 주소 |
| 비공개 칸 | `private.keys` 이름의 칸이 남아 있음 |

허용 목록 밖 링크 호스트는 **경고**만 한다. 공개해도 되는 곳이면 `public_gate.allow_hosts` 에 더한다(허용 호스트는 서버 주소 규칙에서도 빠진다). 프로젝트 고유 규칙은 `public_gate.extra_patterns: [{name, regex}]`.

보고에는 걸린 값을 앞 몇 글자만 남기고 가린다.

## 훅

`hooks/hooks.json` — Bash 도구 실행 직전(PreToolUse). `pk.config.json` 을 작업 폴더에서 위로, 그리고 프로젝트 폴더와 그 바로 아래에서 찾고, 명령에 `deploy.match`(명령 조각 목록)나 `deploy.command` 가 들어 있을 때만 관문을 돌린다. 걸리면 종료 코드 2 로 명령을 막고 한국어로 이유를 알린다. 설정이 없으면 아무것도 하지 않는다.

```json
"deploy": { "command": "bash tools/publish.sh", "match": ["tools/publish.sh", "rsync pk-out"] }
```

## 비공개 페이지 보호

엔진은 암호를 다루지 않는다. 비공개 페이지를 밖에 둘 때 쓸 수 있는 방법(프로젝트가 고른다):

1. 밖에 내지 않는다(로컬에서만 연다). 가장 안전.
2. 접근 제어가 있는 곳에만 올린다(사내 저장소, 로그인이 있는 호스팅).
3. 데이터 파일을 암호화해 올리고 페이지에서 암호를 받아 푼다(예: PBKDF2 로 키를 만들고 AES 로 푸는 방식). 암호 값은 어떤 파일·데이터·커밋에도 적지 않고, 빌드 환경변수나 git 에 올라가지 않는 파일에만 둔다. 이 방식은 엔진 밖에서 프로젝트가 만든다.

공개 작전판에는 비공개 페이지로 가는 링크를 두지 않는다.

## 배포

`deploy.command` 가 비어 있으면 배포하지 않는다(로컬 HTML만). 공개 페이지가 바뀌는 배포는 사용자에게 먼저 묻는다.
