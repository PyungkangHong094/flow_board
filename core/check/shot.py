#!/usr/bin/env python3
"""화면 찍기와 넘침 검사 — 헤드리스 크롬만 쓴다(외부 패키지 없음).

1. 출력 폴더를 이 컴퓨터 안에서만 여는 작은 서버(127.0.0.1)로 띄운다.
2. 페이지마다 `?pkcheck=1` 로 열어 `--dump-dom` 으로 받는다. 페이지의 runtime.js 가 다 그린 뒤
   넘친 상자(scrollWidth > clientWidth), 페이지 가로 넘침, 끊긴 앵커, 그림 오류를 <script id="pk-check"> 에 적어 둔다.
3. 그 페이지 높이로 `--screenshot` 을 찍는다(폭 1440, 390 기본).

사용: python3 core/check/shot.py 출력폴더 [--shots 폴더] [--widths 1440,390] [--pages index,flow] [--json]
크롬 위치: 환경변수 PK_CHROME, 없으면 macOS·리눅스 기본 위치를 찾는다.
"""
import argparse
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "chromium", "chromium-browser",
]


def find_chrome():
    if os.environ.get("PK_CHROME"):
        return os.environ["PK_CHROME"]
    for c in CANDIDATES:
        if os.path.exists(c) or shutil.which(c):
            return c
    return None


def serve(folder):
    handler = functools.partial(QuietHandler, directory=str(folder))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def chrome(cmd, args, timeout=90):
    base = [cmd, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
            "--virtual-time-budget=20000", "--run-all-compositor-stages-before-draw"]
    r = subprocess.run(base + args, capture_output=True, text=True, timeout=timeout)
    return r.stdout


def check_page(cmd, url, width):
    dom = chrome(cmd, [f"--window-size={width},1000", "--dump-dom", url + "?pkcheck=1"])
    m = re.search(r'<script type="application/json" id="pk-check">(.*?)</script>', dom, re.S)
    res = json.loads(m.group(1)) if m else {"error": "검사 결과를 받지 못함(페이지가 다 그려지지 않았거나 스크립트 오류)"}
    hm = re.search(r'data-pk-height="(\d+)"', dom)
    res["height"] = int(hm.group(1)) if hm else None
    return res


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--shots")
    ap.add_argument("--widths", default="1440,390")
    ap.add_argument("--pages")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-height", type=int, default=16000)
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    cmd = find_chrome()
    if not cmd:
        print("크롬을 찾지 못함. PK_CHROME 환경변수에 실행 파일 경로를 넣는다. 화면 검사는 건너뜀.")
        return 3
    manifest = json.loads((out / "pk-manifest.json").read_text(encoding="utf-8"))
    pages = [p for p in manifest["pages"] if not p.get("skipped")]
    if a.pages:
        want = set(a.pages.split(","))
        pages = [p for p in pages if p["id"] in want]
    shots = Path(a.shots) if a.shots else out / "_shots"
    shots.mkdir(parents=True, exist_ok=True)
    httpd = serve(out)
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    report, fail = [], 0
    try:
        for p in pages:
            for w in [int(x) for x in a.widths.split(",")]:
                url = base + p["file"]
                res = check_page(cmd, url, w)
                h = min(max(res.get("height") or 3000, 900), a.max_height)
                png = shots / f"{p['id']}-{w}.png"
                chrome(cmd, [f"--window-size={w},{h}", f"--screenshot={png}", url])
                res.update({"page": p["id"], "width": w, "png": str(png)})
                report.append(res)
                bad = res.get("overflow", [])
                if res.get("error") or res.get("errors") or res.get("broken_anchors"):
                    fail += 1
    finally:
        httpd.shutdown()
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        for r in report:
            if r.get("error"):
                print(f"[{r['page']} {r['width']}] ✗ {r['error']}")
                continue
            print(f"[{r['page']} {r['width']}px] 높이 {r.get('height')} · 그림 {r.get('diagrams', 0)}장 · 넘친 상자 {len(r.get('overflow', []))} · 페이지 가로 넘침 {r.get('page_overflow', 0)}px · 끊긴 앵커 {len(r.get('broken_anchors', []))} · 그림 오류 {len(r.get('errors', []))}")
            for o in r.get("overflow", [])[:8]:
                print(f"    넘침 +{o['over']}px  [{o['plate']}] {o['sel'][:30]} · {o['text']}")
            for x in r.get("broken_anchors", [])[:8]:
                print(f"    끊긴 앵커 #{x}")
            for x in r.get("errors", [])[:4]:
                print(f"    오류 {x}")
            print(f"    → {r['png']}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
