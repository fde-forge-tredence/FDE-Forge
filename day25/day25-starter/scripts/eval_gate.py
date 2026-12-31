"""Given. The "evaluate" stage of the pre-PR check.

Runs the 20 golden questions with today's config/app.json into results/eval_logs.jsonl,
then compares the result with the last approved run (config/eval_baseline.json).
Exit code 0 = pass, 1 = blocked. Writes results/eval_report.json (scripts/promote.py reads it).
"""
import json
import sys
from pathlib import Path

from scripts import run_golden
from src import assistant, monitor, prepr

if __name__ == "__main__":
    root = assistant.ROOT
    cfg = assistant.load_config()
    run_golden.run(root / "results" / "eval_logs.jsonl")
    summ = monitor.summary(monitor.load_logs(root / "results" / "eval_logs.jsonl"))
    baseline = json.loads((root / "config" / "eval_baseline.json").read_text(encoding="utf-8"))
    reasons = prepr.eval_gate(summ, baseline)
    report = {"prompt_version": cfg["prompt_version"], "model": cfg["model"], "passed": not reasons,
              "reasons": reasons, "summary": summ}
    Path(root / "results" / "eval_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"prompt {cfg['prompt_version']}: cost/question {monitor.show(summ['cost_per_question_usd'])}, p95 {summ['p95_ms']} ms, "
          f"wrong numbers {summ['wrong_numbers']}, errors {summ['errors']}")
    print("EVAL GATE PASSED" if not reasons else "EVAL GATE BLOCKED: " + "; ".join(reasons))
    sys.exit(1 if reasons else 0)
