"""Day 24, Challenge B: acceptance tests for .github/workflows/ci.yml. Given: do not edit."""
from pathlib import Path

from scripts.check_ci import WORKFLOW, ci_problems, load
from scripts.local_ci import order


def rules(*prefixes):
    return [p for p in ci_problems(load(), WORKFLOW.read_text(encoding="utf-8")) if p.startswith(prefixes)]


def test_b1_test_job():
    assert rules("W0", "W1", "W2", "W5") == []


def test_b2_build_job():
    assert rules("W0", "W3", "W4") == []


def test_b2_build_runs_after_test():
    jobs = load()["jobs"]
    names = order(jobs)
    assert names.index("test") < names.index("build")


def test_b3_no_secrets_in_the_workflow():
    assert rules("W6") == []
    assert ".env" not in Path(WORKFLOW).read_text(encoding="utf-8").replace(".env.example", "")
