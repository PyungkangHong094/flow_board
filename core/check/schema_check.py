#!/usr/bin/env python3
"""판 데이터(board.json) 규격 검사와 한도 경고. 표준 라이브러리만 쓴다.

- 규격 검사(오류): core/schema/board.schema.json 에 맞는가. JSON Schema 가운데 이 규격이 쓰는 부분만 구현했다
  (type, required, properties, additionalProperties, items, enum, const, anyOf, allOf, pattern, minLength, minItems, minimum, $ref).
- 한도 경고(실패 아님): 층 한도(L0 9 / L1 8×6 / L2 12 / L3 15), 카드 제목 18자, 설명 2줄(48자),
  출처 없는 카드(추정 표시도 없으면), 모르는 상태 낱말, 없는 관문 번호, 끊긴 내부 링크, '지금 여기' 과다.

사용: python3 core/check/schema_check.py board.json [--config pk.config.json] [--json] [-v]
"""
import json
import re
import sys
from pathlib import Path

PK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "core"))
from render.config import load_config, vocab_for  # noqa: E402

SCHEMA = PK / "core" / "schema" / "board.schema.json"
LIMITS = {"L0": 9, "L1_rows": 8, "L1_cols": 6, "L2": 12, "L3": 15, "title": 18, "desc": 48}

TYPES = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}


# ---------- 규격 검사 ----------

def _type_ok(v, t):
    if isinstance(t, list):
        return any(_type_ok(v, x) for x in t)
    if t in ("integer", "number") and isinstance(v, bool):
        return False
    return isinstance(v, TYPES[t])


def _resolve(root, ref):
    node = root
    for part in ref.lstrip("#/").split("/"):
        node = node[part]
    return node


def validate(v, s, root, path="$", errs=None):
    errs = [] if errs is None else errs
    if "$ref" in s:
        return validate(v, _resolve(root, s["$ref"]), root, path, errs)
    if "type" in s and not _type_ok(v, s["type"]):
        errs.append(f"{path}: 형식이 {s['type']} 이어야 함 (지금 {type(v).__name__})")
        return errs
    if "const" in s and v != s["const"]:
        errs.append(f"{path}: 값이 '{s['const']}' 이어야 함")
    if "enum" in s and v not in s["enum"]:
        errs.append(f"{path}: 값 '{v}' 은(는) 허용 목록에 없음 {s['enum']}")
    for x in s.get("allOf", []):
        validate(v, x, root, path, errs)
    if "anyOf" in s:
        results = [validate(v, x, root, path, []) for x in s["anyOf"]]
        if all(results):
            # 블록처럼 type 으로 갈리는 경우, 맞는 갈래의 오류를 자세히 보여 준다
            hit = None
            if isinstance(v, dict) and "type" in v:
                for x, r in zip(s["anyOf"], results):
                    t = x.get("properties", {}).get("type", {})
                    if t.get("const") == v["type"] or v["type"] in t.get("enum", []):
                        hit = r
            if hit:
                errs.extend(hit)
            else:
                errs.append(f"{path}: 허용된 모양 중 어느 것과도 맞지 않음 ({min(results, key=len)[0]})")
    if isinstance(v, str):
        if "pattern" in s and not re.search(s["pattern"], v):
            errs.append(f"{path}: '{v[:30]}' 이(가) 형식 {s['pattern']} 에 맞지 않음")
        if len(v) < s.get("minLength", 0):
            errs.append(f"{path}: 비어 있음")
    if isinstance(v, (int, float)) and not isinstance(v, bool) and "minimum" in s and v < s["minimum"]:
        errs.append(f"{path}: {v} < {s['minimum']}")
    if isinstance(v, dict):
        for k in s.get("required", []):
            if k not in v:
                errs.append(f"{path}: 필수 칸 '{k}' 없음")
        props = s.get("properties", {})
        for k, x in v.items():
            if k in props:
                validate(x, props[k], root, f"{path}.{k}", errs)
            elif s.get("additionalProperties") is False:
                errs.append(f"{path}: 모르는 칸 '{k}'")
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0):
            errs.append(f"{path}: 항목이 {s['minItems']}개 이상이어야 함")
        if "items" in s:
            for i, x in enumerate(v):
                validate(x, s["items"], root, f"{path}[{i}]", errs)
    return errs


# ---------- 한도 경고 ----------

def walk_blocks(blocks, path):
    for i, b in enumerate(blocks or []):
        p = f"{path}[{i}]{'#' + b['id'] if b.get('id') else ''}({b.get('type')})"
        yield b, p
        if b.get("type") == "columns":
            yield from walk_blocks(b.get("blocks"), p + ".blocks")


def mermaid_nodes(src):
    head = (src.strip().splitlines() or [""])[0]
    if head.startswith("erDiagram"):
        return set(re.findall(r"^\s*([A-Za-z_][\w-]*)\s*\{", src, re.M))
    if head.startswith("sequenceDiagram"):
        return set(re.findall(r"^\s*(?:participant|actor)\s+(\w+)", src, re.M))
    return set(re.findall(r"(?:^|-->|---|==>|-\.->|&)\s*([A-Za-z_][\w]*)\s*[\[\(\{>]", src, re.M))


def lint(b, vocab=None):
    vocab = vocab or vocab_for({})
    known = set(vocab["states"]) | set(vocab["state_alias"])
    W = []

    def warn(kind, where, text):
        W.append({"kind": kind, "where": where, "text": text})

    def state_ok(s, where):
        if s and s not in known:
            warn("낱말", where, f"모르는 상태 '{s}' (vocab.states 에 없음)")

    def card(c, where):
        title = c.get("title") or ""
        if len(title) > LIMITS["title"]:
            warn("글자", where, f"카드 제목 {len(title)}자 (한도 {LIMITS['title']}): {title[:30]}")
        note = c.get("note") or c.get("text") or ""
        if len(note) > LIMITS["desc"]:
            warn("글자", where, f"설명 {len(note)}자 (2줄≈{LIMITS['desc']}자): {note[:24]}…")
        if not c.get("src") and c.get("confidence") != "추정":
            warn("출처", where, f"출처 없음, 추정 표시도 없음: {title[:24]}")
        state_ok(c.get("state"), where)

    reg = b.get("registry") or {}
    qids = {q.get("id") for q in reg.get("questions", [])}
    anchors, files = set(), set()
    for pg in b.get("pages", []):
        pf = pg.get("file") or f"{pg.get('id')}.html"
        files.add(pf)
        for blk, _ in walk_blocks(pg.get("blocks"), ""):
            if blk.get("id"):
                anchors.add((pf, blk["id"]))
            if blk.get("type") == "diagrams":
                for d in blk.get("items", []):
                    anchors.add((pf, "d-" + d.get("id", "")))
            if blk.get("type") == "stages":
                for i, s in enumerate(blk.get("items", [])):
                    anchors.add((pf, f"{blk.get('id', 'b')}-s{s.get('n', i + 1)}"))
    links = []

    for pi, pg in enumerate(b.get("pages", [])):
        pfile = pg.get("file") or f"{pg.get('id')}.html"
        for blk, where in walk_blocks(pg.get("blocks"), f"pages[{pi}]#{pg.get('id')}.blocks"):
            t = blk.get("type")
            if blk.get("title") and len(blk["title"]) > 28:
                warn("글자", where, f"판 제목 {len(blk['title'])}자 (권장 28자 이하)")
            if t == "layer-map":
                for fi, f in enumerate(blk.get("floors", [])):
                    n = len(f.get("top", [])) + len(f.get("bottom", [])) + sum(len(c.get("items", [])) for c in f.get("columns", [])) \
                        + (1 if f.get("left") else 0) + (1 if f.get("right") else 0)
                    if n > LIMITS["L0"]:
                        warn("층", f"{where}.floors[{fi}]", f"L0 상자 {n}개 (한도 {LIMITS['L0']})")
                    if len((f.get("steps") or {}).get("items", [])) > LIMITS["L2"]:
                        warn("층", f"{where}.floors[{fi}].steps", f"단계 {len(f['steps']['items'])}개 (한도 {LIMITS['L2']})")
                    for side in ("top", "bottom"):
                        for pj, p in enumerate(f.get(side, [])):
                            for rj, r in enumerate(p.get("rows", [])):
                                for cj, c in enumerate(r.get("cards", [])):
                                    card(c, f"{where}.floors[{fi}].{side}[{pj}].rows[{rj}].cards[{cj}]")
                                    if c.get("next"):
                                        links.append((pfile, c["next"], where))
            elif t == "swimlane":
                stages = blk.get("stages") or vocab["stages"]
                lanes = blk.get("lanes", [])
                if len(lanes) > LIMITS["L1_rows"]:
                    warn("층", where, f"L1 행 {len(lanes)}줄 (한도 {LIMITS['L1_rows']})")
                if len(stages) > LIMITS["L1_cols"]:
                    warn("층", where, f"L1 열 {len(stages)}칸 (한도 {LIMITS['L1_cols']})")
                for li, lane in enumerate(lanes):
                    cards = lane.get("cards", [])
                    if len(cards) > LIMITS["L3"]:
                        warn("층", f"{where}.lanes[{li}] {lane.get('name')}", f"L3 카드 {len(cards)}개 (한도 {LIMITS['L3']})")
                    if sum(1 for c in cards if c.get("state") == "now") > 2:
                        warn("강조", f"{where}.lanes[{li}] {lane.get('name')}", "'지금 여기'가 한 줄에 3개 이상 (1~2개 권장)")
                    for ci, c in enumerate(cards):
                        card(c, f"{where}.lanes[{li}].cards[{ci}]")
                        if c.get("stage", 0) >= len(stages):
                            warn("구조", f"{where}.lanes[{li}].cards[{ci}]", f"stage {c.get('stage')} 이(가) 열 수 {len(stages)}를 넘음")
                        if c.get("next"):
                            links.append((pfile, c["next"], where))
            elif t in ("flow", "sequence", "state", "erd", "diagrams"):
                items = blk.get("items") if t == "diagrams" else [blk]
                for di, d in enumerate(items):
                    n = len(mermaid_nodes(d.get("src", "")))
                    if n > LIMITS["L3"]:
                        warn("층", f"{where} {d.get('id') or d.get('title', '')}", f"L3 그림 요소 {n}개 (한도 {LIMITS['L3']})")
            elif t == "stages":
                items = blk.get("items", [])
                if len(items) > LIMITS["L2"]:
                    warn("층", where, f"L2 단계 {len(items)}개 (한도 {LIMITS['L2']})")
                for si, s in enumerate(items):
                    state_ok(s.get("state"), f"{where}.items[{si}]")
                    for q in s.get("gates", []):
                        if q not in qids:
                            warn("구조", f"{where}.items[{si}]", f"관문 {q} 이(가) registry.questions 에 없음")
            elif t == "cards":
                for ci, c in enumerate(blk.get("items", [])):
                    if len(c.get("title", "")) > LIMITS["title"] + 10:
                        warn("글자", f"{where}.items[{ci}]", f"카드 제목 {len(c['title'])}자: {c['title'][:30]}")
                    state_ok(c.get("state"), f"{where}.items[{ci}]")
            elif t == "timeline":
                for ci, c in enumerate(blk.get("items", [])):
                    state_ok(c.get("state"), f"{where}.items[{ci}]")
            elif t == "gates":
                for q in blk.get("open") or []:
                    if isinstance(q, str) and q not in qids:
                        warn("구조", where, f"관문 {q} 이(가) registry.questions 에 없음")
            elif t == "legend":
                for s in blk.get("states", []):
                    state_ok(s, where)
    for q in reg.get("questions", []):
        if len(q.get("title", "")) > 28:
            warn("글자", f"registry.questions {q.get('id')}", f"미결정 제목 {len(q['title'])}자 (권장 28자 이하): {q['title'][:30]}")
        if not q.get("src"):
            warn("출처", f"registry.questions {q.get('id')}", "미결정에 출처 없음")

    for pfile, href, where in links:
        if href.startswith(("http://", "https://")):
            continue
        f, _, a = href.partition("#")
        f = f or pfile
        if f not in files:
            warn("링크", where, f"없는 페이지로 가는 링크: {href}")
        elif a and (f, a) not in anchors:
            warn("링크", where, f"없는 앵커로 가는 링크: {href}")
    return W


def run(data_path, config_path=None):
    b = json.loads(Path(data_path).read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    cfg = load_config(config_path) if config_path else {}
    return validate(b, schema, schema), lint(b, vocab_for(cfg))


def report(errs, W, verbose=False, head=""):
    print(f"[규격] {head}: " + ("통과" if not errs else f"오류 {len(errs)}건"))
    for e in errs[:60]:
        print("  ✗", e)
    print(f"[한도·출처·링크] 경고 {len(W)}건 (실패 아님)")
    by = {}
    for w in W:
        by.setdefault(w["kind"], []).append(w)
    for kind, items in by.items():
        print(f"  - {kind}: {len(items)}건")
        for w in items[: (10 ** 6 if verbose else 5)]:
            print(f"      {w['where']}: {w['text']}")
        if len(items) > 5 and not verbose:
            print(f"      … 외 {len(items) - 5}건 (-v 로 전부)")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cfg = argv[argv.index("--config") + 1] if "--config" in argv else None
    errs, W = run(argv[0], cfg)
    if "--json" in argv:
        print(json.dumps({"errors": errs, "warnings": W}, ensure_ascii=False, indent=1))
    else:
        report(errs, W, "-v" in argv, argv[0])
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
