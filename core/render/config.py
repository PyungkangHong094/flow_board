"""pk.config.json 읽기. 경로는 config 파일이 있는 폴더 기준이다.

칸(모두 선택, data 만 사실상 필수):
  name            프로젝트 이름(표지에 데이터의 project.name 이 없을 때)
  data            판 데이터 파일 (기본 "board.json")
  out             출력 폴더 (기본 "pk-out")
  vocab           낱말 덮어쓰기: states, state_alias, stages, link_labels, diagram_roles
  theme.tokens    색·선 토큰 덮어쓰기 {"--panel": "#eef"}
  private         비공개: keys(공개 출력에서 지울 칸 이름), pages(비공개 페이지 id)
  public_gate     공개 관문: allow_hosts, allow_emails, extra_patterns[{name, regex}], private_keys
  refresh         페이지가 데이터 파일을 다시 읽는 간격(초, 0 이면 안 읽음. 기본 60)
  deploy          배포(선택): command(사람이 돌리는 명령), match(훅이 알아볼 명령 조각 목록)
  assets          mermaid, font 주소 (기본 CDN)
"""
import json
from pathlib import Path

PK = Path(__file__).resolve().parents[2]
DEFAULT_VOCAB = PK / "core" / "schema" / "vocab.default.json"

DEFAULTS = {
    "data": "board.json",
    "out": "pk-out",
    "refresh": 60,
    "private": {"keys": ["people", "tasks", "feed", "author", "email", "phone"], "pages": []},
    "public_gate": {"allow_hosts": [], "allow_emails": [], "extra_patterns": []},
    "assets": {
        "mermaid": "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js",
        "font": "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css",
    },
}


def _merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text(encoding="utf-8"))
    cfg = _merge(DEFAULTS, cfg)
    cfg["_root"] = str(path.parent)
    cfg["_path"] = str(path)
    return cfg


def resolve(cfg, rel):
    p = Path(rel)
    return p if p.is_absolute() else Path(cfg.get("_root", ".")) / p


def vocab_for(cfg):
    base = json.loads(DEFAULT_VOCAB.read_text(encoding="utf-8"))
    base.pop("_note", None)
    v = (cfg or {}).get("vocab") or {}
    out = _merge(base, {k: x for k, x in v.items() if k != "stages"})
    if v.get("stages"):
        out["stages"] = v["stages"]
    return out
