"""Day 24. Given: do not edit. Check .github/workflows/ci.yml against the team's CI rules.

  python -m scripts.check_ci
It reads the workflow only. To run it, use python -m scripts.local_ci (on your laptop) or push to GitHub.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

WORKFLOW = Path(".github/workflows/ci.yml")
SECRET = re.compile(r"(api[_-]?key|token|password|secret)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}", re.I)


def load(path: Path = WORKFLOW) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    if isinstance(data, dict) and True in data:       # YAML reads the word on as True
        data["on"] = data.pop(True)
    return data if isinstance(data, dict) else {}


def runs(job: dict) -> str:
    return "\n".join(str(s.get("run", "")) for s in job.get("steps", []) if isinstance(s, dict))


def needs(job: dict) -> list[str]:
    n = job.get("needs", [])
    return [n] if isinstance(n, str) else list(n or [])


def ci_problems(wf: dict, text: str = "") -> list[str]:
    """Every CI rule that is broken. text is the raw file, for the secret check."""
    if not wf:
        return ["W0 .github/workflows/ci.yml is missing or empty"]
    problems = []
    on = wf.get("on", {})
    on = {on: None} if isinstance(on, str) else ({k: None for k in on} if isinstance(on, list) else (on or {}))
    if "push" not in on or "pull_request" not in on:
        problems.append("W1 run on every push and every pull request")
    jobs = wf.get("jobs") or {}
    test = jobs.get("test")
    if not test:
        problems.append("W2 needs a job called test")
    else:
        r = runs(test)
        if "scripts.check_locked" not in r:
            problems.append("W2 the test job must check the locked files (python -m scripts.check_locked)")
        if "pytest" not in r:
            problems.append("W2 the test job must run pytest")
        for s in test.get("steps", []):
            v = (s.get("with") or {}).get("python-version") if isinstance(s, dict) else None
            if v is not None and (not isinstance(v, str) or tuple(int(x) for x in re.findall(r"\d+", v)[:2]) < (3, 11)):
                problems.append(f"W5 python-version must be a quoted version, 3.11 or newer (found {v!r})")
    build = jobs.get("build")
    if not build:
        problems.append("W3 needs a job called build")
    else:
        if "test" not in needs(build):
            problems.append("W3 the build job must wait for the test job (needs: test)")
        if not re.search(r"docker (compose )?build", runs(build)):
            problems.append("W4 the build job must build the Docker image (docker build or docker compose build)")
    if SECRET.search(text):
        problems.append("W6 no secret values in the workflow: use GitHub secrets")
    return problems


def gate_problems(wf: dict) -> list[str]:
    """Challenge 2: the quality gate runs in CI, after the tests pass."""
    jobs = (wf or {}).get("jobs") or {}
    for name, job in jobs.items():
        if "scripts.quality_gate" in runs(job):
            if name == "test" or "test" in needs(job):
                r = runs(job)
                if name == "test" and r.index("scripts.quality_gate") < r.index("pytest"):
                    return ["W7 run the quality gate after pytest"]
                return []
            return ["W7 the job that runs the quality gate must wait for the test job (needs: test)"]
    return ["W7 no job runs python -m scripts.quality_gate"]


def main() -> None:
    text = WORKFLOW.read_text(encoding="utf-8") if WORKFLOW.exists() else ""
    wf = load()
    problems = ci_problems(wf, text)
    for p in problems:
        print(f"  {p}")
    print("CI check: clean" if not problems else f"CI check: {len(problems)} problem(s)")
    gate = gate_problems(wf)
    print("Quality gate in CI: " + ("yes" if not gate else "not yet (" + gate[0] + ")"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
