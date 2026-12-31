"""Day 24. Given: do not edit. How many of the night merge's faults are fixed? It does not say which.

  python -m scripts.check_night
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from scripts.check_ci import load, needs
from scripts.check_docker import instructions
from scripts.night_merge import MARK


def fixed() -> list[bool]:
    import importlib

    import t2s.guard
    guard = importlib.reload(t2s.guard)
    out = [all(w in guard.FORBIDDEN for w in ("ATTACH", "DETACH"))]
    ignore = {l.strip().rstrip("/") for l in Path(".dockerignore").read_text(encoding="utf-8").splitlines()}
    out.append(".env" in ignore)
    cmd = " ".join(r for w, r in instructions(Path("Dockerfile").read_text(encoding="utf-8")) if w in ("CMD", "ENTRYPOINT"))
    out.append("0.0.0.0" in cmd and "127.0.0.1" not in cmd and "localhost" not in cmd)
    compose = yaml.safe_load(Path("docker-compose.yml").read_text(encoding="utf-8")) or {}
    env = ((compose.get("services") or {}).get("dashboard") or {}).get("environment") or {}
    if isinstance(env, list):
        env = dict(str(e).split("=", 1) for e in env if "=" in str(e))
    out.append(str(env.get("STORE_API_URL", "")).rstrip("/") == "http://api:8000")
    build = (load().get("jobs") or {}).get("build") or {}
    out.append("test" in needs(build))
    return out


def main() -> None:
    if not MARK.exists():
        sys.exit("The night merge has not happened yet: python -m scripts.night_merge")
    f = fixed()
    print(f"Night-merge faults fixed: {sum(f)} of {len(f)}")
    sys.exit(0 if all(f) else 1)


if __name__ == "__main__":
    main()
