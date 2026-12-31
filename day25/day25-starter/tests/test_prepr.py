"""Given (src/prepr.py, pre-pr.yml): the pre-PR check and its workflow. These pass from the start."""
import re
import sys
from pathlib import Path


from src import prepr

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["lint", "test", "evaluate", "scan", "document"]


def test_prepr1_run_stage_pass_and_fail():
    ok = prepr.run_stage("hello", ["python", "-c", "print('first'); print('all good')"])
    assert ok["stage"] == "hello" and ok["ok"] is True and ok["last_line"] == "all good"
    assert isinstance(ok["seconds"], float)
    bad = prepr.run_stage("bad", [sys.executable, "-c", "import sys; sys.exit('broken here')"])
    assert bad["ok"] is False and bad["last_line"] == "broken here"


def test_prepr2_chain_stops_at_first_red():
    calls = []

    def fake(name, cmd):
        calls.append(name)
        return {"stage": name, "ok": name != "test", "seconds": 0.1, "last_line": name}
    out = prepr.run_chain([{"name": n, "cmd": []} for n in STAGES], runner=fake)
    assert calls == ["lint", "test"]
    assert [r["ok"] for r in out] == [True, False, None, None, None]
    assert out[4] == {"stage": "document", "ok": None, "seconds": 0.0, "last_line": "skipped"}


def test_prepr3_gate():
    base = {"cost_per_question_usd": 0.000089, "p95_ms": 1310}
    good = {"wrong_numbers": 0, "errors": 0, "cost_per_question_usd": 0.000106, "p95_ms": 1572}
    assert prepr.eval_gate(good, base) == []
    bad = {"wrong_numbers": 3, "errors": 1, "cost_per_question_usd": 0.000597, "p95_ms": 2367}
    assert prepr.eval_gate(bad, base) == ["wrong numbers: 3", "errors: 1", "cost per question up 571%", "p95 up 81%"]


def test_prepr4_workflow_runs_on_pr_in_order():
    from scripts.check_ready import workflow_jobs
    text = (ROOT / ".github" / "workflows" / "pre-pr.yml").read_text(encoding="utf-8")
    assert "on:\n  pull_request:\n    branches: [main]" in text
    assert workflow_jobs(text) == STAGES
    jobs = {}
    for block in re.split(r"\n  (?=[A-Za-z0-9_-]+:\s*\n)", text.split("\njobs:", 1)[1])[1:]:
        jobs[block.split(":", 1)[0]] = block
    assert "needs:" not in jobs["lint"]
    for before, after in zip(STAGES, STAGES[1:]):
        assert f"needs: {before}" in jobs[after]
    for name, block in jobs.items():
        assert f"python -m scripts.pre_pr --only {name}" in block
