"""Day 24, Challenges 1 and 2: acceptance tests. Given: do not edit."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from gates.quality import check, load_rules, run_gates, verdict
from scripts.check_ci import gate_problems, load

ROOT = Path(__file__).resolve().parent.parent
CH1 = pytest.mark.skipif(not (ROOT / ".night_merge.json").exists(),
                         reason="Challenge 1 starts with: python -m scripts.night_merge")
CH2 = pytest.mark.skipif(not (ROOT / "config" / "gates.json").exists(),
                         reason="Challenge 2 starts when config/gates.json exists")


def filled(path, headings, min_words):
    """Every heading is in the file, and the text under each has at least min_words words (TODO lines ignored)."""
    text = Path(path).read_text(encoding="utf-8")
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    found = {p.splitlines()[0].strip(): " ".join(l for l in p.splitlines()[1:] if "TODO" not in l) for p in parts}
    return {h: len(found.get(h, "").split()) for h in headings if len(found.get(h, "").split()) < min_words}


# ---------- Challenge 1: the night merge ----------

@CH1
def test_ch1_every_fault_fixed():
    from scripts.check_night import fixed
    f = fixed()
    assert all(f), f"Night-merge faults fixed: {sum(f)} of {len(f)}"


@CH1
def test_ch1_incident_report():
    short = filled("results/incident.md", ["What broke", "Why CI did not catch all of it", "What we changed so it cannot happen again"], 40)
    assert short == {}, f"Too short (words): {short}"


@CH1
def test_ch1_own_check_exists_and_passes():
    own = Path("tests/test_day24_own.py")
    assert own.exists(), "Write your own check in tests/test_day24_own.py"
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(own)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-500:]


@CH1
def test_ch1_own_check_catches_the_silent_faults(tmp_path):
    """Your test must FAIL on a copy of the repo where the API listens on 127.0.0.1 and the dashboard calls localhost."""
    assert Path("tests/test_day24_own.py").exists(), "Write your own check in tests/test_day24_own.py"
    copy = tmp_path / "repo"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".venv", ".git", "data", "results", "__pycache__", ".pytest_cache", "htmlcov"))
    (copy / "Dockerfile").write_text((copy / "Dockerfile").read_text(encoding="utf-8").replace("0.0.0.0", "127.0.0.1"), encoding="utf-8")
    c = copy / "docker-compose.yml"
    c.write_text(c.read_text(encoding="utf-8").replace("http://api:8000", "http://localhost:8000"), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_day24_own.py"],
                       cwd=copy, capture_output=True, text=True)
    assert r.returncode != 0, "Your own check still passes when the API listens on 127.0.0.1 and the dashboard calls localhost"


# ---------- Challenge 2: quality gates ----------

@CH2
def test_ch2_check_min_and_max():
    assert check("rag_score", 0.8, {"min": 0.75, "level": "fail"}) == \
        {"gate": "rag_score", "value": 0.8, "limit": ">= 0.75", "level": "fail", "ok": True}
    assert check("x", 3, {"max": 2, "level": "warn"}) == {"gate": "x", "value": 3, "limit": "<= 2", "level": "warn", "ok": False}
    assert check("x", 0.75, {"min": 0.75, "level": "fail"})["ok"] is True
    assert check("x", 2, {"max": 2})["level"] == "fail"


@CH2
def test_ch2_a_missing_measure_fails():
    assert check("x", None, {"min": 0.5, "level": "fail"})["ok"] is False
    got = run_gates({"a": 1.0}, {"a": {"min": 0.9, "level": "fail"}, "b": {"max": 0, "level": "fail"}})
    assert [(r["gate"], r["ok"]) for r in got] == [("a", True), ("b", False)]


@CH2
def test_ch2_verdict():
    ok = {"ok": True, "level": "fail"}
    assert verdict([ok, ok]) == ("GREEN", 0)
    assert verdict([ok, {"ok": False, "level": "warn"}]) == ("GREEN with 1 warning(s)", 0)
    assert verdict([{"ok": False, "level": "fail"}, {"ok": False, "level": "fail"}, {"ok": False, "level": "warn"}]) == \
        ("RED: 2 gate(s) failed", 1)


@CH2
def test_ch2_limits_are_the_clients():
    rules = load_rules()
    want = {"rag_score": ("min", 0.75, "fail"), "rag_citation_fails": ("max", 2, "fail"), "sql_accuracy": ("min", 0.8, "fail"),
            "sql_should_refuse": ("max", 0, "fail"), "kb_coverage": ("min", 1.0, "fail"),
            "kb_relevance": ("min", 0.9, "fail"), "kb_stale": ("max", 0, "warn")}
    got = {k: (("min" if "min" in r else "max"), r.get("min", r.get("max")), r.get("level", "fail")) for k, r in rules.items()}
    assert got == want


@CH2
def test_ch2_gate_runs_in_ci():
    assert gate_problems(load()) == []


@CH2
def test_ch2_gate_write_up():
    short = filled("results/gates.md", ["Today's numbers", "The gate catches a bad change", "Why these limits"], 40)
    assert short == {}, f"Too short (words): {short}"
