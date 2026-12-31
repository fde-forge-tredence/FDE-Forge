"""Day 21. Given: do not edit. The SQL accuracy score on the client's 20 questions (Challenge D).

  python -m scripts.sql_score                      your prompt, one try per question
  python -m scripts.sql_score --agent              Talk 4: with retries
  python -m scripts.sql_score --template FILE      score another prompt file
Writes the table to results/sql_score.md.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from t2s.agent import agent_answer
from t2s.ground import PROMPT_PATH, answer_sql
from t2s.guard import open_read_only
from t2s.score import accuracy, grade

QUESTIONS = Path("eval/sql_questions.json")
OUT = Path("results/sql_score.md")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--agent", action="store_true")
    p.add_argument("--provider", default="standin", choices=["standin", "gemini", "anthropic"])
    p.add_argument("--template", default=str(PROMPT_PATH))
    args = p.parse_args()
    items = json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    conn = open_read_only()
    rows, statuses = [], []
    try:
        for item in items:
            if args.agent:
                r = agent_answer(item["question"], provider=args.provider, template_path=args.template)
            else:
                r = answer_sql(item["question"], provider=args.provider, template_path=args.template)
            status = grade(item, r["sql"], conn)
            statuses.append(status)
            rows.append((item["id"], status, r["sql"].replace("\n", " ")))
    finally:
        conn.close()
    acc = accuracy(statuses)
    width = max(len(s) for s in statuses)
    for qid, status, sql in rows:
        print(f"{qid}  {status:<{width}}  {sql[:70]}")
    print(f"SQL accuracy: {acc['right']}/{acc['total']} = {acc['score']:.2f}")
    print("  " + "   ".join(f"{k} {v}" for k, v in acc["by_status"].items()))
    OUT.parent.mkdir(exist_ok=True)
    lines = ["# SQL accuracy", "", f"Prompt: `{args.template}`. Agent: {'yes' if args.agent else 'no'}. Model: {args.provider}.", "",
             f"**SQL accuracy: {acc['right']}/{acc['total']} = {acc['score']:.2f}**", "",
             "| Question | Status | SQL |", "|---|---|---|"]
    lines += [f"| {q} | {s} | `{sql}` |" for q, s, sql in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()
