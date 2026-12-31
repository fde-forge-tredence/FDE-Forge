"""Given: the pre-PR check. Run every stage in order; stop at the first red one.

The stages and their commands are in config/prepr.json:
lint -> test -> evaluate -> scan -> document.
GitHub Actions runs the same stages (.github/workflows/pre-pr.yml).
"""
import subprocess
import sys
import time


def run_stage(name: str, cmd: list[str]) -> dict:
    """Run one stage's command and report on it.

    Replace a first word "python" with sys.executable (the Python of your venv).
    Run it with subprocess.run(..., capture_output=True, text=True).
    Return {"stage": name, "ok": exit code is 0, "seconds": time taken, 1 decimal,
            "last_line": the last non-empty line of stdout + stderr, or ""}.
    """
    if cmd and cmd[0] == "python":
        cmd = [sys.executable] + cmd[1:]
    start = time.perf_counter()
    done = subprocess.run(cmd, capture_output=True, text=True)
    lines = [ln for ln in (done.stdout + "\n" + done.stderr).splitlines() if ln.strip()]
    return {"stage": name, "ok": done.returncode == 0, "seconds": round(time.perf_counter() - start, 1),
            "last_line": lines[-1].strip() if lines else ""}


def run_chain(stages: list[dict], runner=run_stage) -> list[dict]:
    """Run the stages in order with runner(name, cmd). Stop at the first one that is not ok.

    Every stage after the red one is NOT run. It gets
    {"stage": name, "ok": None, "seconds": 0.0, "last_line": "skipped"}.
    Return one dict per stage, in order.
    """
    out, failed = [], False
    for s in stages:
        if failed:
            out.append({"stage": s["name"], "ok": None, "seconds": 0.0, "last_line": "skipped"})
            continue
        result = runner(s["name"], s["cmd"])
        out.append(result)
        failed = not result["ok"]
    return out


def eval_gate(summ: dict, baseline: dict, max_rise_pct: float = 20.0) -> list[str]:
    """Compare this run's summary with the last approved run (baseline). Return the reasons to block.

    Block, in this order, when:
      - wrong_numbers is above 0             -> "wrong numbers: <n>"
      - errors is above 0                    -> "errors: <n>"
      - cost_per_question_usd rose more than max_rise_pct % over the baseline
                                             -> "cost per question up <x>%"
      - p95_ms rose more than max_rise_pct % -> "p95 up <x>%"
    <x> = the rise in percent, rounded to a whole number. Empty list = the gate passes.
    """
    reasons = []
    if summ["wrong_numbers"] > 0:
        reasons.append(f"wrong numbers: {summ['wrong_numbers']}")
    if summ["errors"] > 0:
        reasons.append(f"errors: {summ['errors']}")
    for key, label in [("cost_per_question_usd", "cost per question"), ("p95_ms", "p95")]:
        rise = (summ[key] - baseline[key]) / baseline[key] * 100
        if rise > max_rise_pct:
            reasons.append(f"{label} up {round(rise)}%")
    return reasons
