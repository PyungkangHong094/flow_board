#!/usr/bin/env python3
"""pk 명령 하나로 묶기. 표준 라이브러리만 쓴다.

  python3 core/pk.py init   <폴더>                 새 프로젝트 뼈대(pk.config.json, board.json, pk.plan.md)
  python3 core/pk.py scan   <폴더> [--state 파일]   폴더 돌아보기(무엇이 있나, 지난번과 무엇이 바뀌었나)
  python3 core/pk.py render [--config pk.config.json] [--out 폴더] [--include-private]
  python3 core/pk.py check  [--config pk.config.json] [--no-shot] [--shots 폴더]
                            규격 → 공개 관문 → 화면 찍기·넘침 순서로 돌리고 한 장으로 보고
  python3 core/pk.py gate   --config … | --out … | --file …
  python3 core/pk.py shot   <출력폴더> [--shots 폴더]
"""
import json
import shutil
import sys
from pathlib import Path

PK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PK / "core"))


def opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def cmd_init(argv):
    if not argv or argv[0].startswith("-"):
        print("사용: pk.py init <폴더>")
        return 2
    d = Path(argv[0])
    d.mkdir(parents=True, exist_ok=True)
    made = []
    for src, dst in [("pk.config.new.json", "pk.config.json"), ("board.new.json", "board.json"), ("pk.plan.md", "pk.plan.md")]:
        t = d / dst
        if t.exists():
            print(f"  있음, 건드리지 않음: {t}")
            continue
        shutil.copy(PK / "templates" / src, t)
        made.append(str(t))
    for m in made:
        print("  만듦:", m)
    print("다음: pk.plan.md 에 판 설계를 적고, board.json 을 채운 뒤 `pk.py render` 와 `pk.py check`.")
    return 0


def cmd_check(argv):
    from check.schema_check import report, run as schema_run
    from check.public_gate import run as gate_run
    from render.config import load_config, resolve
    from render.render import render
    cfgp = opt(argv, "--config", "pk.config.json")
    cfg = load_config(cfgp)
    data = resolve(cfg, cfg["data"])
    rc = 0
    print("① 규격")
    errs, W = schema_run(data, cfgp)
    report(errs, W, "-v" in argv, str(data))
    if errs:
        return 1
    print("\n② 생성")
    if render(cfgp) != 0:
        return 1
    print("\n③ 공개 관문")
    found, warns, scanned = gate_run(config=cfgp)
    print(f"  파일 {len(scanned)}개 · 차단 {len(found)}건 · 경고 {len(warns)}건" + ("" if not found else " → 자세히: pk.py gate --config " + cfgp))
    for x in found[:10]:
        print(f"    ✗ {x['rule']}: {x['match']} ({Path(x['where']).name})")
    if found:
        rc = 1
    if "--no-shot" not in argv:
        print("\n④ 화면 찍기·넘침 (1440·390)")
        from check.shot import main as shot_main
        out = resolve(cfg, cfg["out"])
        args = [str(out)] + (["--shots", opt(argv, "--shots")] if "--shots" in argv else [])
        r = shot_main(args)
        rc = rc or (1 if r == 1 else 0)
    print("\n⑤ 사실 대조는 사람(또는 pk-checker 에이전트)이 한다: 카드의 출처를 열어 판의 글과 맞는지 본다.")
    print("\n결과: " + ("통과" if rc == 0 else "고칠 것 있음"))
    return rc


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    c, rest = argv[0], argv[1:]
    if c in ("init", "check") and any(x in ("-h", "--help") for x in rest):
        print(__doc__)
        return 0
    if c == "init":
        return cmd_init(rest)
    if c == "scan":
        from collect.scan import main as m
        return m(rest)
    if c == "render":
        from render.render import main as m
        return m(rest)
    if c == "check":
        return cmd_check(rest)
    if c == "gate":
        from check.public_gate import main as m
        return m(rest)
    if c == "shot":
        from check.shot import main as m
        return m(rest)
    if c == "lint":
        from check.schema_check import main as m
        return m(rest)
    print("모르는 명령:", c)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
