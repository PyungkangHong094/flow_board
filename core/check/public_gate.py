#!/usr/bin/env python3
"""공개 관문 — 공개 페이지로 나가는 데이터에 나가면 안 되는 것이 있는지 본다.

막는 것(차단):
  이메일 · 전화번호 · 토큰·키 모양(sk-, sk-ant-, ghp_, github_pat_, glpat-, xox?-, AKIA, JWT(eyJ…), sb_secret_, 개인 키) ·
  비밀값 대입(password=…, api_key: …) · 서버 주소(IP, localhost:포트, 배포·DB 호스팅 주소) ·
  비공개 칸(config.private.keys, 기본 people/tasks/feed/author/email/phone)
알리는 것(경고): 허용 목록(public_gate.allow_hosts)에 없는 링크 호스트.

대상:
  --config pk.config.json   그 설정으로 임시 폴더에 새로 만들어 공개 페이지 데이터를 본다(가장 정확). 출력 폴더가 있으면 그것도 본다.
  --out 폴더                이미 만든 출력 폴더의 공개 페이지(pk-manifest.json 기준)
  --file 아무.json|.js      파일 하나를 통째로 공개 데이터로 보고 검사(다른 형식의 데이터를 미리 볼 때)

종료 코드: 0 통과(경고는 있을 수 있음), 1 차단할 것이 있음, 2 사용법 오류.
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

PK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "core"))
from render.config import load_config, resolve  # noqa: E402

BLOCK = [
    ("이메일", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("전화번호", r"(?<![\d.])(?:\+\d{1,3}[ -]?)?(?:0\d{1,2}|1[016789])[ -]?\d{3,4}[ -]\d{4}(?![\d.])|(?<![\d.])01[016789]\d{7,8}(?![\d.])"),
    ("토큰·키", r"sk-ant-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|glpat-[A-Za-z0-9_-]{16,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|sb_secret_[A-Za-z0-9_-]{10,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("개인 키", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("비밀값 대입", r"(?i)\b(?:password|passwd|secret|token|api[_-]?key|access[_-]?token|client[_-]?secret)\b\s*[:=]\s*['\"]?[^\s'\",]{6,}"),
    ("IP 주소", r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])"),
    ("내부 주소", r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0)(?::\d+)?\b"),
    ("서버 주소", r"\b[\w.-]+\.(?:up\.railway\.app|railway\.app|supabase\.co|herokuapp\.com|onrender\.com|fly\.dev|ngrok(?:-free)?\.(?:app|io)|amazonaws\.com|azurewebsites\.net|run\.app|cloudfunctions\.net|internal|vercel\.app)\b"),
    ("DB 접속 주소", r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://\S+"),
]
URL = re.compile(r"https?://[^\s\"'<>)\]]+")


def load_public_text(path):
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    return t


def keys_in(obj, keys, path="$"):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in keys:
                hits.append(f"{path}.{k}")
            hits += keys_in(v, keys, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += keys_in(v, keys, f"{path}[{i}]")
    return hits


def scan_text(text, label, gate, private_keys):
    found, warns = [], []
    allow_hosts = set(gate.get("allow_hosts") or [])
    allow_emails = set(gate.get("allow_emails") or [])
    rules = BLOCK + [(p.get("name", "사용자 규칙"), p["regex"]) for p in gate.get("extra_patterns") or []]
    for name, rx in rules:
        for m in re.finditer(rx, text):
            s = m.group(0)
            if name == "이메일" and (s in allow_emails or s.split("@")[1] in allow_hosts):
                continue
            if name in ("서버 주소", "IP 주소") and any(s == h or s.endswith("." + h) for h in allow_hosts):
                continue
            ctx = text[max(0, m.start() - 30): m.end() + 20].replace("\n", " ")
            found.append({"rule": name, "match": mask(s), "where": label, "context": mask_ctx(ctx, s)})
    # 비공개 칸
    body = text
    if body.lstrip().startswith("window."):
        body = body.split("=", 1)[1].rstrip().rstrip(";")
    try:
        obj = json.loads(body)
        for h in keys_in(obj, set(private_keys)):
            found.append({"rule": "비공개 칸", "match": h.rsplit(".", 1)[-1], "where": label, "context": h})
    except Exception:
        pass
    hosts = {}
    for u in URL.findall(text):
        h = urlparse(u).hostname or ""
        if h and not any(h == a or h.endswith("." + a) for a in allow_hosts):
            hosts[h] = hosts.get(h, 0) + 1
    for h, n in sorted(hosts.items(), key=lambda x: -x[1]):
        warns.append({"rule": "허용 목록 밖 링크", "match": h, "where": label, "context": f"{n}곳"})
    return found, warns


def mask(s):
    """비밀값을 보고에 그대로 다시 적지 않는다."""
    if len(s) <= 8:
        return s[:2] + "…"
    return s[:6] + "…" + f"({len(s)}자)"


def mask_ctx(ctx, s):
    """문맥 안의 다른 걸린 값도 모두 가린다."""
    for _, rx in BLOCK:
        ctx = re.sub(rx, lambda m: mask(m.group(0)), ctx)
    # 잘려서 규칙에 안 걸리는 긴 토막도 가린다
    return re.sub(r"[A-Za-z0-9_-]{12,}", lambda m: mask(m.group(0)), ctx)


def manifest_files(out):
    m = json.loads((Path(out) / "pk-manifest.json").read_text(encoding="utf-8"))
    files = []
    for p in m["pages"]:
        if p.get("public") and not p.get("skipped"):
            files.append(Path(out) / p["data"])  # 틀(HTML)은 엔진 것이고 내용은 모두 데이터 파일에 있다
    return files


def run(config=None, out=None, file=None):
    found, warns, scanned = [], [], []
    gate, private_keys = {}, ["people", "tasks", "feed", "author", "email", "phone"]
    targets = []
    if config:
        cfg = load_config(config)
        gate = cfg.get("public_gate") or {}
        private_keys = list((cfg.get("private") or {}).get("keys") or []) + list(gate.get("private_keys") or [])
        from render.render import render
        tmp = Path(tempfile.mkdtemp(prefix="pk-gate-"))
        if render(config, tmp, quiet=True) != 0:
            return [{"rule": "생성 실패", "match": "", "where": str(config), "context": "규격 오류로 공개 데이터를 만들 수 없음"}], [], []
        targets += manifest_files(tmp)
        o = resolve(cfg, cfg["out"])
        if (o / "pk-manifest.json").exists():
            targets += manifest_files(o)
    if out:
        targets += manifest_files(out)
    if file:
        targets.append(Path(file))
    for t in targets:
        if not t.exists():
            continue
        f, w = scan_text(load_public_text(t), str(t), gate, private_keys)
        found += f
        warns += w
        scanned.append(str(t))
    return found, warns, scanned


def main(argv):
    ap = argparse.ArgumentParser(description="pk 공개 관문")
    ap.add_argument("--config")
    ap.add_argument("--out")
    ap.add_argument("--file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not (a.config or a.out or a.file):
        ap.print_help()
        return 2
    found, warns, scanned = run(a.config, a.out, a.file)
    if a.json:
        print(json.dumps({"blocked": found, "warnings": warns, "scanned": scanned}, ensure_ascii=False, indent=1))
        return 1 if found else 0
    print(f"[공개 관문] 파일 {len(scanned)}개 검사 · 차단 {len(found)}건 · 경고 {len(warns)}건")
    by = {}
    for x in found:
        by.setdefault(x["rule"], []).append(x)
    for rule, xs in by.items():
        print(f"  ✗ {rule}: {len(xs)}건")
        for x in xs[:5]:
            print(f"      {x['match']}  ·  {Path(x['where']).name}  ·  …{x['context']}…")
    if warns:
        hosts = {}
        for w in warns:
            hosts[w["match"]] = w["context"]
        print("  ! 허용 목록 밖 링크 호스트: " + ", ".join(f"{h}({c})" for h, c in list(hosts.items())[:12]))
        print("    (공개해도 되는 곳이면 pk.config.json 의 public_gate.allow_hosts 에 더한다)")
    print("  → " + ("통과" if not found else "막음: 위 항목을 데이터 파일에서 지우거나 비공개 칸으로 옮긴 뒤 다시 만든다"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
