"""Given. The production-readiness checklist. Run:  python -m scripts.check_ready

Prints PASS or FAILED for each item. It does not say what is wrong: finding that is your job.
  R1  the pre-PR check is green
  R2  no secrets anywhere in the repo
  R3  each SKILL.md has name, description, version and owner
  R4  each SKILL.md has its constraint blocks and the right required tests
  R5  every CHANGELOG entry says how to roll it back
  R6  the runbook has every section filled in
  R7  the runbook quotes the facts of the 30-31 Dec incident
  R8  branch protection matches the pre-PR workflow and protects main
  R9  every number we monitor has an alert limit
"""
import json
import re
import subprocess
import sys


from scripts import scan_secrets
from src import assistant, monitor

ROOT = assistant.ROOT
SKILLS = sorted((ROOT / ".github" / "skills").glob("*/SKILL.md"))
RUNBOOK_SECTIONS = ["Detect", "Decide", "Roll back", "Verify", "Tell the client"]


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def _sections(text):
    out, key = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = []
        elif key:
            out[key].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def _front(text):
    """The key: value lines of a SKILL.md front matter (nested keys too, e.g. version under metadata)."""
    out = {}
    for line in text.splitlines():
        m = re.match(r"^\s*([A-Za-z_]+):\s*(.*?)\s*$", line)
        if m and m.group(2):
            out[m.group(1)] = m.group(2).strip("'\"")
    return out


def workflow_jobs(text):
    """The job names in a GitHub Actions file: the 2-space keys under jobs:."""
    body = text.split("\njobs:", 1)[1] if "\njobs:" in text else ""
    return re.findall(r"^  ([A-Za-z0-9_-]+):\s*$", body, flags=re.M)


def r1():
    return subprocess.run([sys.executable, "-m", "scripts.pre_pr"], cwd=ROOT, capture_output=True).returncode == 0


def r2():
    return not scan_secrets.scan([str(ROOT)])


def r3():
    for f in SKILLS:
        front = _front(f.read_text(encoding="utf-8").split("---")[1])
        if not (front.get("name") and front.get("description") and front.get("version") and front.get("owner")):
            return False
    return len(SKILLS) == 2


def r4():
    for f in SKILLS:
        text = f.read_text(encoding="utf-8")
        for block in ["### Locked files", "### Forbidden", "### Required tests"]:
            if block not in text:
                return False
        required = text.split("### Required tests", 1)[1].split("\n## ", 1)[0]
        if "python -m scripts.pre_pr" not in required:
            return False
    return len(SKILLS) == 2


def r5():
    entries = _sections(_read("CHANGELOG.md"))
    versions = [k for k in entries if re.match(r"v\d", k)]
    return bool(versions) and all(re.search(r"^Rollback: \S", entries[k], flags=re.M) for k in versions)


def r6():
    s = _sections(_read("docs/runbook.md"))
    return all(s.get(name) and "TODO" not in s[name] for name in RUNBOOK_SECTIONS)


def r7():
    from src import incident
    facts = incident.incident_summary(ROOT / "logs" / "incident_night.jsonl")
    text = _read("docs/runbook.md")
    needed = [facts["from_version"], facts["to_version"], monitor.show(facts["cost_per_q_before"]),
              monitor.show(facts["cost_per_q_after"])] + [str(s) for s in facts["wrong_stores"]]
    return all(n in text for n in needed)


def r8():
    p = json.loads(_read("ops/branch_protection.json"))
    jobs = workflow_jobs(_read(".github/workflows/pre-pr.yml"))
    rsc = p.get("required_status_checks") or {}
    reviews = p.get("required_pull_request_reviews") or {}
    return (sorted(rsc.get("contexts", [])) == sorted(jobs) and rsc.get("strict") is True
            and p.get("enforce_admins") is True and reviews.get("required_approving_review_count", 0) >= 1
            and p.get("allow_force_pushes") is False and p.get("allow_deletions") is False)


def r9():
    limits = json.loads(_read("config/alerts.json"))
    return all(k in limits for k in ["error_rate_pct", "p95_ms", "cost_per_question_usd", "wrong_numbers"])


ITEMS = {"R1": r1, "R2": r2, "R3": r3, "R4": r4, "R5": r5, "R6": r6, "R7": r7, "R8": r8, "R9": r9}


def check(item):
    try:
        return bool(ITEMS[item]())
    except Exception:
        return False


if __name__ == "__main__":
    results = {k: check(k) for k in ITEMS}
    for k, ok in results.items():
        print(f"{k}  {'PASS' if ok else 'FAILED'}")
    print(f"\n{sum(results.values())} of {len(results)} ready.")
    sys.exit(0 if all(results.values()) else 1)
