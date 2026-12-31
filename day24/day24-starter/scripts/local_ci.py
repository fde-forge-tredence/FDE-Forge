"""Day 24. Given: do not edit. Run .github/workflows/ci.yml on your laptop, the way GitHub Actions would.

  python -m scripts.local_ci              every job, in order (a job waits for the jobs it needs)
  python -m scripts.local_ci --job test   one job only
  python -m scripts.local_ci --no-docker  skip steps that call docker

What it does, for each job: runs every "run:" step in this folder (each line of a step in turn), and stops the
job at the first step that fails (exit code not 0), like GitHub. A job whose needed job failed is not run.
What it cannot do: "uses:" steps (actions/checkout, actions/setup-python) only exist on GitHub, so they
are skipped; your laptop already has the code and Python. Steps that call docker are skipped if Docker
is not installed; GitHub runs them.
Ends with CI: GREEN or CI: RED, and exit code 0 or 1.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time

from scripts.check_ci import WORKFLOW, load, needs


def order(jobs: dict) -> list[str]:
    """Job names so that every job comes after the jobs it needs."""
    done: list[str] = []
    while len(done) < len(jobs):
        ready = [n for n in jobs if n not in done and all(d in done for d in needs(jobs[n]) if d in jobs)]
        if not ready:
            raise SystemExit("CI: RED   the jobs need each other in a circle; check the needs: lines")
        done.append(ready[0])
    return done


def run_job(name: str, job: dict, no_docker: bool) -> tuple[bool, int]:
    """Run one job's steps. Return (passed, steps skipped)."""
    skipped = 0
    for i, step in enumerate(job.get("steps", []), 1):
        label = step.get("name") or step.get("uses") or str(step.get("run", "")).splitlines()[0]
        if "uses" in step:
            print(f"  [{i}] skip   {label}  (GitHub only)")
            continue
        cmd = str(step.get("run", "")).strip()
        if "docker" in cmd.split() or cmd.startswith("docker"):
            if no_docker or shutil.which("docker") is None:
                print(f"  [{i}] skip   {label}  (needs Docker; GitHub runs it)")
                skipped += 1
                continue
        start = time.time()
        print(f"  [{i}] run    {label}")
        code = 0
        for line in [l for l in cmd.splitlines() if l.strip()]:   # one line at a time, so it works in Windows cmd too
            code = subprocess.run(line, shell=True).returncode
            if code != 0:
                break
        took = time.time() - start
        if code != 0:
            print(f"  [{i}] FAILED {label}  (exit code {code}, {took:.0f}s)")
            return False, skipped
        print(f"  [{i}] ok     {label}  ({took:.0f}s)")
    return True, skipped


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--job")
    p.add_argument("--no-docker", action="store_true")
    args = p.parse_args()
    wf = load()
    jobs = wf.get("jobs") or {}
    if not jobs:
        print(f"CI: RED   no jobs found in {WORKFLOW}")
        sys.exit(1)
    names = [args.job] if args.job else order(jobs)
    status: dict[str, str] = {}
    skipped = 0
    for name in names:
        if name not in jobs:
            print(f"CI: RED   no job called {name}")
            sys.exit(1)
        blocked = [d for d in needs(jobs[name]) if status.get(d) in ("failed", "not run")]
        if blocked:
            print(f"job {name}: not run, because {', '.join(blocked)} did not pass")
            status[name] = "not run"
            continue
        print(f"job {name}")
        ok, s = run_job(name, jobs[name], args.no_docker)
        skipped += s
        status[name] = "passed" if ok else "failed"
    print("Jobs: " + "   ".join(f"{n} {s}" for n, s in status.items()))
    green = all(s == "passed" for s in status.values())
    note = f"   ({skipped} docker step(s) skipped)" if skipped else ""
    print(("CI: GREEN" if green else "CI: RED") + note)
    sys.exit(0 if green else 1)


if __name__ == "__main__":
    main()
