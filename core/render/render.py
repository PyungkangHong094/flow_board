#!/usr/bin/env python3
"""판 생성기: pk.config.json + 판 데이터(board.json) → 페이지(HTML)들. 표준 라이브러리만 쓴다.

페이지마다 두 파일을 만든다.
  <file>.html         틀(테마 CSS·부품 JS를 안에 품음). 손으로 고치지 않는다.
  <id>.data.js        그 페이지에 필요한 데이터만. 공개 페이지에는 비공개 칸을 지운 데이터가 들어간다.
그리고 pk-manifest.json (어떤 페이지가 공개인지, 어떤 데이터 파일을 쓰는지) — 검사·공개 관문이 읽는다.

비공개 페이지(public:false)는 --include-private 를 줄 때만 만든다. 보호(암호 등)는 엔진이 하지 않는다:
skills/making-boards/references/private-pages.md 를 본다.

사용: python3 core/render/render.py --config pk.config.json [--out 폴더] [--include-private] [--force]
"""
import argparse
import copy
import json
import sys
from datetime import datetime
from pathlib import Path

PK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "core"))
from render.config import load_config, resolve, vocab_for  # noqa: E402
from render.mermaid_theme import THEME_VARIABLES, theme  # noqa: E402

COMPONENTS = ["util", "srctag", "card", "legend", "swimlane", "layermap", "diagram", "stages", "blocks", "live", "runtime"]
DIAGRAM_TYPES = {"flow", "sequence", "state", "erd", "diagrams"}


def strip_keys(v, keys):
    """비공개 칸 이름을 깊이 상관없이 지운다."""
    if isinstance(v, dict):
        return {k: strip_keys(x, keys) for k, x in v.items() if k not in keys}
    if isinstance(v, list):
        return [strip_keys(x, keys) for x in v]
    return v


def walk(blocks):
    for b in blocks or []:
        yield b
        if b.get("type") == "columns":
            yield from walk(b.get("blocks"))


def theme_diagrams(page, vocab, notes):
    for b in walk(page.get("blocks")):
        if b.get("type") not in DIAGRAM_TYPES:
            continue
        items = b.get("items", []) if b["type"] == "diagrams" else [b]
        for x in items:
            x["src"], unknown = theme(x.get("src", ""), vocab["diagram_roles"], vocab["states"])
            if unknown:
                notes.append(f"그림 {x.get('id') or b.get('id') or b.get('title')}: 테마에 없는 역할 이름 {unknown} (vocab.diagram_roles 에 더하면 색이 붙는다)")


def page_has_diagrams(page):
    return any(b.get("type") in DIAGRAM_TYPES for b in walk(page.get("blocks")))


def build_html(cfg, vocab, page, data_file, refresh):
    css = (PK / "core/theme/tokens.css").read_text(encoding="utf-8") + "\n" + (PK / "core/theme/base.css").read_text(encoding="utf-8")
    over = (cfg.get("theme") or {}).get("tokens") or {}
    if over:
        css += "\n:root {" + " ".join(f"{k}: {v};" for k, v in over.items() if k.startswith("--")) + "}\n"
    js = "\n".join((PK / f"core/components/{c}.js").read_text(encoding="utf-8") for c in COMPONENTS)
    mermaid_vars = dict(THEME_VARIABLES, **((cfg.get("theme") or {}).get("mermaid") or {}))
    head_js = (f"window.PK_V = {json.dumps(vocab, ensure_ascii=False)};\n"
               f"window.PK_MERMAID_THEME = {json.dumps(mermaid_vars, ensure_ascii=False)};\n"
               f"window.PK_REFRESH = {int(refresh)};\nwindow.PK_DATA_FILE = {json.dumps(data_file)};\n")
    mermaid = f'<script src="{cfg["assets"]["mermaid"]}"></script>\n' if page_has_diagrams(page) else ""
    robots = '<meta name="robots" content="noindex, nofollow">\n' if cfg.get("noindex", True) else ""
    return f"""<!DOCTYPE html>
<html lang="{cfg.get('lang', 'ko')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{_esc(page['title'])}</title>
<link rel="stylesheet" href="{cfg['assets']['font']}">
<!-- pk 가 만든 파일이다. 손으로 고치지 말고 데이터 파일을 고친 뒤 다시 만든다. -->
<style>
{css}
</style>
<script>{head_js}</script>
<script src="{data_file}"></script>
{mermaid}</head>
<body>
<main>
  <div class="eyebrow" id="eyebrow"></div>
  <h1 id="title"></h1>
  <div class="cover-meta" id="meta"></div>
  <div class="toc" id="toc"></div>
  <div id="plates"></div>
</main>
<script>
{js}
</script>
</body>
</html>
"""


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(config_path, out=None, include_private=False, force=False, quiet=False):
    cfg = load_config(config_path)
    vocab = vocab_for(cfg)
    data_path = resolve(cfg, cfg["data"])
    board = json.loads(data_path.read_text(encoding="utf-8"))

    from check.schema_check import SCHEMA, validate  # 규격이 틀리면 만들지 않는다
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errs = validate(board, schema, schema)
    if errs and not force:
        print("규격 오류로 만들지 않음 (--force 로 무시):", file=sys.stderr)
        for e in errs[:30]:
            print("  ✗", e, file=sys.stderr)
        return 2

    out = Path(out) if out else resolve(cfg, cfg["out"])
    out.mkdir(parents=True, exist_ok=True)
    project = dict(board.get("project") or {})
    project.setdefault("name", cfg.get("name", ""))
    if cfg.get("version_file") and resolve(cfg, cfg["version_file"]).exists():
        project["version"] = resolve(cfg, cfg["version_file"]).read_text().strip()
    generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    private_pages = set((cfg.get("private") or {}).get("pages") or [])
    private_keys = set((cfg.get("private") or {}).get("keys") or [])
    manifest, notes = {"generated_at": generated, "pages": []}, []

    for page in board["pages"]:
        page = copy.deepcopy(page)
        public = page.get("public", True) and page["id"] not in private_pages
        if not public and not include_private:
            manifest["pages"].append({"id": page["id"], "public": False, "skipped": True})
            notes.append(f"비공개 페이지 '{page['id']}' 는 건너뜀 (--include-private 로 만든다)")
            continue
        page.setdefault("file", "index.html" if page["id"] == "index" else f"{page['id']}.html")
        registry = copy.deepcopy(board.get("registry") or {})
        if public:
            page["blocks"] = [b for b in page["blocks"] if b.get("public", True)]
            registry["questions"] = [q for q in registry.get("questions", []) if not q.get("private")]
        theme_diagrams(page, vocab, notes)
        data = {"project": project, "registry": registry, "page": page, "generated_at": generated,
                "pages": [{"id": p["id"], "file": p.get("file") or ("index.html" if p["id"] == "index" else f"{p['id']}.html"), "title": p["title"]}
                          for p in board["pages"] if p.get("public", True) or not public]}
        if public:
            data = strip_keys(data, private_keys)
        data_file = f"{page['id']}.data.js"
        (out / data_file).write_text("window.PK_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
        (out / page["file"]).write_text(build_html(cfg, vocab, page, data_file, cfg.get("refresh", 60)), encoding="utf-8")
        manifest["pages"].append({"id": page["id"], "file": page["file"], "data": data_file, "public": public,
                                  "blocks": len(page["blocks"]), "diagrams": page_has_diagrams(page)})
    (out / "pk-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    if not quiet:
        made = [p for p in manifest["pages"] if not p.get("skipped")]
        print(f"생성: {out}  ·  페이지 {len(made)}장 ({', '.join(p['file'] + ('' if p['public'] else ' [비공개]') for p in made)})  ·  {generated}")
        for n in notes:
            print("  ·", n)
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description="pk 판 생성기")
    ap.add_argument("--config", default="pk.config.json")
    ap.add_argument("--out")
    ap.add_argument("--include-private", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    return render(a.config, a.out, a.include_private, a.force)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
