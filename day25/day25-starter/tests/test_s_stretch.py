"""Stretch S1 to S3: merge rules, the readiness checklist, the incident and its runbook."""
import json
from pathlib import Path

import pytest

from scripts import check_ready
from src import incident, release

ROOT = Path(__file__).resolve().parent.parent
PROT = {"required_status_checks": {"strict": True, "contexts": ["lint", "test", "evaluate", "scan", "document"]},
        "enforce_admins": True,
        "required_pull_request_reviews": {"required_approving_review_count": 1},
        "allow_force_pushes": False, "allow_deletions": False}
GREEN = {n: "success" for n in ["lint", "test", "evaluate", "scan", "document"]}


def pr(**kw):
    base = {"number": 1, "author_is_admin": False, "up_to_date": True, "approvals": 1, "checks": dict(GREEN)}
    base.update(kw)
    return base


# ---------- S1: can this PR merge? ----------
def test_s1_green_pr_merges():
    assert release.can_merge(pr(), PROT) == []


def test_s1_failed_pending_missing_checks():
    checks = dict(GREEN, evaluate="failure", scan="pending")
    del checks["document"]
    assert release.can_merge(pr(checks=checks), PROT) == [
        "check evaluate failure", "check scan pending", "check document missing"]


def test_s1_out_of_date_and_reviews():
    assert release.can_merge(pr(up_to_date=False, approvals=0), PROT) == [
        "branch out of date", "needs 1 approval(s), has 0"]


def test_s1_hidden_rules():
    # read ops/branch_protection.md carefully
    assert release.can_merge(pr(checks=dict(GREEN, test="skipped")), PROT) == ["check test skipped"]
    renamed = dict(GREEN)
    renamed["Test"] = renamed.pop("test")
    assert release.can_merge(pr(checks=renamed), PROT) == ["check test missing"]
    loose = dict(PROT, enforce_admins=False, required_pull_request_reviews=None)
    assert release.can_merge(pr(author_is_admin=True, checks={}, approvals=0), loose) == []
    assert release.can_merge(pr(author_is_admin=True, approvals=0), PROT) == ["needs 1 approval(s), has 0"]
    not_strict = dict(PROT, required_status_checks={"strict": False, "contexts": ["test"]})
    assert release.can_merge(pr(up_to_date=False), not_strict) == []


# ---------- S2: the readiness checklist ----------
@pytest.mark.parametrize("item", ["R2", "R3", "R4", "R5", "R6", "R9"])
def test_s2_ready(item):
    assert check_ready.check(item), f"{item} FAILED"


# ---------- S3: the incident ----------
def test_s3_incident_facts():
    f = incident.incident_summary(ROOT / "logs" / "incident_night.jsonl")
    assert list(f) == ["change_ts", "from_version", "to_version", "cost_per_q_before", "cost_per_q_after",
                       "p95_before", "p95_after", "errors_after", "wrong_stores", "extra_cost_usd"]
    assert f["change_ts"] == "2026-12-30T21:09:51"
    assert (f["from_version"], f["to_version"]) == ("v1", "v2")
    assert f["cost_per_q_before"] == pytest.approx(0.000089) and f["cost_per_q_after"] == pytest.approx(0.000591)
    assert (f["p95_before"], f["p95_after"], f["errors_after"]) == (1306, 2353, 1)
    assert f["wrong_stores"] == [155, 216]
    assert f["extra_cost_usd"] == pytest.approx(0.0477)


def test_s3_runbook_quotes_the_facts():
    assert check_ready.check("R7")


def test_s3_other_log(tmp_path):
    from tests.helpers import rec, write
    rows = [rec(ts="2026-12-31T10:00:00", prompt_version="v3", store=7, cost_usd=0.001),
            rec(ts="2026-12-31T09:00:00", prompt_version="v1", store=7, cost_usd=0.0005),
            rec(ts="2026-12-31T10:30:00", prompt_version="v3", store=9, numbers_ok=False, cost_usd=0.002),
            rec(ts="2026-12-31T10:40:00", prompt_version="v3", store=9, numbers_ok=False, cost_usd=0.003)]
    f = incident.incident_summary(write(tmp_path / "x.jsonl", rows, extra_lines=[
        "", json.dumps({"ts": "2026-12-31T08:00:00", "event": "health", "status": "ok"})]))
    assert f["change_ts"] == "2026-12-31T10:00:00" and f["to_version"] == "v3"
    assert f["wrong_stores"] == [9] and f["cost_per_q_after"] == pytest.approx(0.002)
    assert f["extra_cost_usd"] == pytest.approx(0.0045)
