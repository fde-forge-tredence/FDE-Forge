"""Day 24. Given: do not edit. Challenge 1 starts here. Do not read this file before you have finished.

  python -m scripts.night_merge

It plays last night's merge of a teammate's branch, "Small cleanups before the holidays", into your
repo. Run it ONCE, after Challenge A and Challenge B are done and python -m scripts.check_docker and
python -m scripts.check_ci are both clean. It changes several files and prints nothing about what.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MARK = Path(".night_merge.json")


def edit(path: str, old: str, new: str, regex: bool = False, count: int = 1) -> None:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    changed = re.sub(old, new, text, count=count, flags=re.M) if regex else text.replace(old, new, count)
    if changed == text:
        sys.exit(f"Could not apply the merge to {path}. Finish Challenge A and Challenge B first.")
    p.write_text(changed, encoding="utf-8")


def tidy(path: str, line: str) -> None:
    p = Path(path)
    if p.exists():
        text = p.read_text(encoding="utf-8")
        p.write_text(text.rstrip("\n") + "\n" + line + "\n", encoding="utf-8")


def main() -> None:
    if MARK.exists():
        sys.exit("The night merge is already in your repo. Fix the build.")
    from scripts.check_ci import ci_problems, load
    from scripts.check_docker import all_problems
    if any(all_problems().values()) or ci_problems(load(), ""):
        sys.exit("First make python -m scripts.check_docker and python -m scripts.check_ci clean (Challenge A and Challenge B).")
    edit("t2s/guard.py", "\"ATTACH\", \"DETACH\",\n             ", "\n             ")
    edit(".dockerignore", r"^\.env/?\s*$\n?", "", regex=True)
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    cmd = [l for l in dockerfile.splitlines() if l.strip().upper().startswith(("CMD", "ENTRYPOINT")) and "0.0.0.0" in l]
    if not cmd:
        sys.exit("Could not apply the merge to Dockerfile. Finish Challenge A first.")
    edit("Dockerfile", cmd[-1], cmd[-1].replace("0.0.0.0", "127.0.0.1"))
    edit("docker-compose.yml", "http://api:8000", "http://localhost:8000")
    edit(".github/workflows/ci.yml", r"^[ \t]*needs:[ \t]*\[?[ \t]*test[ \t]*\]?[ \t]*\n", "", regex=True)
    for path, line in [("app/settings.py", "# tidy: imports sorted"), ("rag/pipeline.py", "# tidy: comments"),
                       ("README.md", ""), ("requirements.txt", "# pinned list checked 29 Dec"),
                       ("docs/definition_of_done.md", ""), ("app/api.py", "# tidy: spacing"),
                       ("gates/kb.py", "# tidy: names")]:
        tidy(path, line)
    MARK.write_text(json.dumps({"merged": "Small cleanups before the holidays", "files": 12}), encoding="utf-8")
    print("Merged: Small cleanups before the holidays (12 files changed).")


if __name__ == "__main__":
    main()
