#!/usr/bin/env python3
"""PreToolUse(Bash) 훅 본체. 배포 명령이 실행되기 전에 공개 관문을 돌린다.

- 표준 입력으로 훅 JSON(tool_name, tool_input.command, cwd)을 받는다.
- pk.config.json 을 찾는다: 작업 폴더에서 위로, 그리고 CLAUDE_PROJECT_DIR 과 그 바로 아래 폴더들.
- 그 설정의 deploy.match(명령 조각 목록)나 deploy.command 가 실행할 명령에 들어 있을 때만 검사한다.
  설정이 없거나 배포 명령이 아니면 아무것도 하지 않는다(종료 코드 0).
- 막을 것이 있으면 종료 코드 2 와 한국어 안내(표준 오류)로 그 명령을 막는다.
"""
import json
import os
import sys
from pathlib import Path

PK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "core"))


def configs(cwd):
    seen, out = set(), []
    p = Path(cwd or ".").resolve()
    for d in [p, *p.parents]:
        f = d / "pk.config.json"
        if f.exists() and f not in seen:
            seen.add(f); out.append(f)
    proj = os.environ.get("CLAUDE_PROJECT_DIR")
    if proj and Path(proj).is_dir():
        for f in [Path(proj) / "pk.config.json", *Path(proj).glob("*/pk.config.json")]:
            if f.exists() and f.resolve() not in seen:
                seen.add(f.resolve()); out.append(f.resolve())
    return out


def matches(cmd, cfg):
    dep = cfg.get("deploy") or {}
    pats = [x for x in (dep.get("match") or []) if x] + ([dep["command"]] if dep.get("command") else [])
    return [x for x in pats if x in cmd]


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return 0
    if ev.get("tool_name") != "Bash":
        return 0
    cmd = (ev.get("tool_input") or {}).get("command") or ""
    from render.config import load_config
    from check.public_gate import run
    for f in configs(ev.get("cwd")):
        try:
            cfg = load_config(f)
        except Exception:
            continue
        hit = matches(cmd, cfg)
        if not hit:
            continue
        found, warns, _ = run(config=str(f))
        if found:
            by = {}
            for x in found:
                by.setdefault(x["rule"], 0)
                by[x["rule"]] += 1
            lines = [f"[pk 공개 관문] 배포 명령({hit[0]})을 막았습니다. 공개 페이지로 나갈 데이터에 나가면 안 되는 것이 있습니다.",
                     "  " + ", ".join(f"{k} {v}건" for k, v in by.items()),
                     f"  설정: {f}",
                     f"  자세히 보기: python3 {PK}/core/check/public_gate.py --config {f}",
                     "  데이터 파일에서 지우거나 비공개 칸·비공개 페이지로 옮긴 뒤 다시 생성하고 배포하세요. 사용자에게 먼저 알리세요."]
            print("\n".join(lines), file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
