"""Day 24. Given: do not edit. Measure the answers, compare with config/gates.json, pass or fail the build.

  python -m scripts.quality_gate                                         the current prompts
  python -m scripts.quality_gate --sql-template prompts/sql_generate_v0.md   try an older SQL prompt
  python -m scripts.quality_gate --rag-template prompts/x.md             try another RAG prompt
Needs data/store and data/analytics/rossmann.db (python -m scripts.build_store, python -m scripts.build_sql_db).
No API key: both assistants use their stand-in models. Ends with exit code 0 (pass) or 1 (fail).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from gates.quality import load_rules, run_gates, verdict
from rag.baseline import grade as rag_grade
from rag.baseline import load_golden, summarise
from rag.pipeline import TEMPLATE, answer
from rag.store import load_store
from scripts.kb_check import measure as kb_measure
from src.dashboard_data import load_kept
from t2s.ground import PROMPT_PATH, answer_sql
from t2s.guard import open_read_only
from t2s.score import accuracy
from t2s.score import grade as sql_grade


def measure_rag(template: Path) -> dict:
    store, df, text = load_store(), load_kept(), template.read_text(encoding="utf-8")
    grades = [rag_grade(q, answer(q["question"], store, df, text, "standin", 3)) for q in load_golden()]
    s = summarise(grades)
    return {"rag_score": s["score"], "rag_citation_fails": s["citation"]}


def measure_sql(template: Path) -> dict:
    items = json.loads(Path("eval/sql_questions.json").read_text(encoding="utf-8"))["questions"]
    conn = open_read_only()
    try:
        statuses = [sql_grade(i, answer_sql(i["question"], provider="standin", template_path=str(template))["sql"], conn)
                    for i in items]
    finally:
        conn.close()
    acc = accuracy(statuses)
    return {"sql_accuracy": acc["score"], "sql_should_refuse": statuses.count("should refuse")}


def measure_kb() -> dict:
    m = kb_measure(3)
    return {"kb_coverage": m["coverage"]["share"], "kb_relevance": m["relevance"]["share"], "kb_stale": len(m["stale"])}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--rag-template", type=Path, default=TEMPLATE)
    p.add_argument("--sql-template", type=Path, default=PROMPT_PATH)
    args = p.parse_args()
    measures = {**measure_rag(args.rag_template), **measure_sql(args.sql_template), **measure_kb()}
    results = run_gates(measures, load_rules())
    print(f"{'Gate':<20}{'Value':>7}  {'Limit':<8}{'Level':<6}Result")
    for r in results:
        mark = "pass" if r["ok"] else ("FAIL" if r["level"] == "fail" else "warn")
        print(f"{r['gate']:<20}{str(r['value']):>7}  {r['limit']:<8}{r['level']:<6}{mark}")
    text, code = verdict(results)
    print(f"Quality gate: {text}")
    sys.exit(code)


if __name__ == "__main__":
    main()
