#!/usr/bin/env python3
"""폴더 돌아보기 — 대상 폴더에 무엇이 있는지 모르는 채로 시작해, 사실 수집의 출발점이 될 목록을 만든다. 읽기만 한다.

찾는 것:
  - git 저장소: 현재 브랜치, 머리 커밋(해시·날짜·제목), 브랜치 목록, 최근 커밋 N개 (git log 만 쓴다. fetch 하지 않는다)
  - 문서: md/txt/pdf/docx/html 개수와 폴더별 분포, 제목 줄
  - 코드: 확장자별 파일 수, 눈에 띄는 파일(README, 빌드 파일, 스키마·마이그레이션, API 명세, 도커)
  - 날짜가 붙은 기록 폴더(회의·일지 등 파일 이름이 YYYY-MM-DD 로 시작하는 것)
--state 파일을 주면 지난번 결과와 비교해 바뀐 것(새 커밋, 새·바뀐 파일)만 따로 적고, 이번 결과를 그 파일에 남긴다.

사용: python3 core/collect/scan.py 대상폴더 [--state .pk/scan-state.json] [--commits 15] [--json]
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", "out", "target", ".venv", "venv", "__pycache__", ".gradle", ".idea", ".vscode", "coverage", ".turbo", "pk-out"}
DOC_EXT = {".md", ".txt", ".pdf", ".docx", ".html", ".rst", ".adoc"}
CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".kt", ".go", ".rs", ".rb", ".php", ".cs", ".swift", ".dart", ".sql", ".sh", ".vue", ".svelte", ".scala", ".c", ".cpp", ".h"}
NOTABLE = re.compile(r"(?i)^(readme(\..*)?|package\.json|pyproject\.toml|requirements\.txt|pom\.xml|build\.gradle(\.kts)?|go\.mod|cargo\.toml|dockerfile|docker-compose\.ya?ml|openapi\.(ya?ml|json)|swagger\.(ya?ml|json)|schema\.(sql|prisma|graphql)|.*\.prisma|agents\.md|claude\.md|changelog(\.md)?|makefile|vercel\.json|railway\.(json|toml)|supabase|.*migration.*)$")
SECRET_FILE = re.compile(r"(?i)(^\.env(\..*)?$|secret|credential|\.pem$|\.key$|id_rsa)")
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def repo_info(path, n):
    fmt = "%h\t%ad\t%an\t%s"
    log = git(path, "log", f"-{n}", "--date=format:%Y-%m-%d %H:%M", f"--format={fmt}")
    commits = [dict(zip(["sha", "at", "author", "subject"], l.split("\t", 3))) for l in log.splitlines() if l]
    branches = [b.strip().lstrip("* ") for b in git(path, "branch", "-a", "--format=%(refname:short)").splitlines() if b.strip()]
    return {
        "path": str(path), "branch": git(path, "rev-parse", "--abbrev-ref", "HEAD"),
        "head": commits[0] if commits else None, "branches": branches[:40], "branch_count": len(branches),
        "commits": commits, "commit_total": int(git(path, "rev-list", "--count", "HEAD") or 0),
        "remote": re.sub(r"//[^@/]+@", "//", git(path, "remote", "get-url", "origin")),  # 주소 안의 계정·토큰은 지운다
    }


def first_heading(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f):
                if line.startswith("#"):
                    return line.strip("# \n")[:80]
                if i > 30:
                    break
    except Exception:
        pass
    return ""


def scan(root, n_commits=15, max_files=20000):
    root = Path(root).resolve()
    repos, docs, notable, secrets, dated = [], [], [], [], defaultdict(list)
    ext, by_dir = Counter(), Counter()
    files_meta = {}
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        if (d / ".git").exists():
            repos.append(repo_info(d, n_commits))
        dirnames[:] = sorted(x for x in dirnames if x not in SKIP_DIRS and not x.startswith("."))
        for fn in sorted(filenames):
            count += 1
            if count > max_files:
                break
            p = d / fn
            rel = str(p.relative_to(root))
            sfx = p.suffix.lower()
            if SECRET_FILE.search(fn):
                secrets.append(rel)   # 이름만 적고 열지 않는다
                continue
            try:
                st = p.stat()
            except OSError:
                continue
            files_meta[rel] = [int(st.st_mtime), st.st_size]
            if sfx in CODE_EXT:
                ext[sfx] += 1
            if sfx in DOC_EXT:
                docs.append({"path": rel, "title": first_heading(p) if sfx == ".md" else ""})
                by_dir[str(Path(rel).parent)] += 1
            if NOTABLE.match(fn):
                notable.append(rel)
            m = DATED.match(fn)
            if m:
                dated[str(Path(rel).parent)].append(m.group(1))
    return {
        "root": str(root), "scanned_at": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
        "repos": repos, "code_ext": dict(ext.most_common()), "notable": notable[:200],
        "docs": {"count": len(docs), "by_dir": dict(by_dir.most_common(30)), "list": docs[:300]},
        "dated_folders": {k: {"count": len(v), "first": min(v), "last": max(v)} for k, v in dated.items()},
        "secret_like_files": secrets[:50], "file_count": len(files_meta),
        "_files": files_meta,
    }


def diff(prev, cur):
    out = {"new_commits": {}, "new_files": [], "changed_files": [], "removed_files": []}
    pf, cf = prev.get("_files", {}), cur.get("_files", {})
    out["new_files"] = sorted(set(cf) - set(pf))[:200]
    out["removed_files"] = sorted(set(pf) - set(cf))[:200]
    out["changed_files"] = sorted(k for k in set(cf) & set(pf) if cf[k] != pf[k])[:200]
    old_heads = {r["path"]: (r.get("head") or {}).get("sha") for r in prev.get("repos", [])}
    for r in cur["repos"]:
        old = old_heads.get(r["path"])
        if old is None:
            out["new_commits"][r["path"]] = "새 저장소"
            continue
        if (r.get("head") or {}).get("sha") != old:
            new = git(r["path"], "log", "--date=format:%Y-%m-%d %H:%M", "--format=%h\t%ad\t%s", f"{old}..HEAD") if old else ""
            out["new_commits"][r["path"]] = [l.split("\t", 2) for l in new.splitlines()][:50] or "머리 커밋이 바뀜(이전 커밋을 찾지 못함)"
    out["changed"] = any([out["new_commits"], out["new_files"], out["changed_files"], out["removed_files"]])
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--state")
    ap.add_argument("--commits", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    cur = scan(a.root, a.commits)
    changes = None
    if a.state:
        sp = Path(a.state)
        if sp.exists():
            changes = diff(json.loads(sp.read_text(encoding="utf-8")), cur)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(cur, ensure_ascii=False), encoding="utf-8")
    view = {k: v for k, v in cur.items() if k != "_files"}
    if changes is not None:
        view["changes"] = changes
    if a.json:
        print(json.dumps(view, ensure_ascii=False, indent=1))
        return 0
    print(f"[돌아보기] {cur['root']} · 파일 {cur['file_count']}개 · {cur['scanned_at']}")
    for r in cur["repos"]:
        h = r.get("head") or {}
        print(f"  저장소 {Path(r['path']).relative_to(cur['root']) if r['path'] != cur['root'] else '.'} · {r['branch']} · 커밋 {r['commit_total']} · 브랜치 {r['branch_count']} · 머리 {h.get('sha', '-')} {h.get('at', '')} {h.get('subject', '')[:50]}")
    print(f"  코드: " + ", ".join(f"{k} {v}" for k, v in list(cur["code_ext"].items())[:10]))
    print(f"  문서 {cur['docs']['count']}개: " + ", ".join(f"{k} {v}" for k, v in list(cur["docs"]["by_dir"].items())[:8]))
    if cur["dated_folders"]:
        print("  날짜 붙은 기록: " + ", ".join(f"{k} {v['count']}개({v['first']}~{v['last']})" for k, v in cur["dated_folders"].items()))
    print("  눈에 띄는 파일: " + ", ".join(cur["notable"][:15]))
    if cur["secret_like_files"]:
        print(f"  비밀값일 수 있는 파일 {len(cur['secret_like_files'])}개 (열지 않음): " + ", ".join(cur["secret_like_files"][:5]))
    if changes is not None:
        print(f"  지난번과 비교: " + ("바뀐 것 없음" if not changes["changed"] else
              f"새 커밋 {sum(len(v) if isinstance(v, list) else 1 for v in changes['new_commits'].values())} · 새 파일 {len(changes['new_files'])} · 바뀐 파일 {len(changes['changed_files'])} · 지운 파일 {len(changes['removed_files'])}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
