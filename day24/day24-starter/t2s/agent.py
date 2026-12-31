"""Day 21, Talk 4. Given: do not edit. Agentic querying: try, read the error, try again.

A one-shot pipeline gives up when the SQL fails. An agent loops:
    look at the schema -> write SQL -> check it -> if a check fails, tell the model why -> try again
with a hard limit on tries. Two rules keep it safe:
- A safety block (check_sql) is never retried. A model must not be helped to get around the guard.
- Only schema and SQL errors go back to the model. Nothing else changes between tries.
"""
from __future__ import annotations

from pathlib import Path

from t2s.ground import PROMPT_PATH, build_sql_prompt, extract_sql, schema_card
from t2s.guard import check_sql, open_read_only, run_safe
from t2s.model import DB_PATH
from t2s.score import schema_problems
from t2s.standin import generate

MAX_TRIES = 3


def agent_answer(question: str, db_path: Path = DB_PATH, provider: str = "standin",
                 template_path: Path = PROMPT_PATH, max_tries: int = MAX_TRIES) -> dict:
    conn = open_read_only(db_path)
    try:
        card = schema_card(conn)
        template = Path(template_path).read_text(encoding="utf-8")
        feedback, tries = "", []
        for n in range(1, max_tries + 1):
            prompt = build_sql_prompt(question, card, template) + feedback
            sql = extract_sql(generate(prompt, provider))
            step = {"try": n, "sql": sql, "problems": []}
            tries.append(step)
            if sql == "REFUSE":
                return {"question": question, "sql": sql, "tries": tries, "stopped": "refused",
                        "problems": [], "columns": [], "rows": [], "truncated": False}
            blocked = check_sql(sql)
            if blocked:
                step["problems"] = blocked
                return {"question": question, "sql": sql, "tries": tries, "stopped": "blocked by the guard",
                        "problems": blocked, "columns": [], "rows": [], "truncated": False}
            step["problems"] = schema_problems(sql, conn)
            if not step["problems"]:
                result = run_safe(sql, db_path)
                return {"question": question, "sql": sql, "tries": tries, "stopped": "ran", **result}
            feedback = (f"\n\nYour previous SQL was:\n{sql}\nIt failed: {'; '.join(step['problems'])}.\n"
                        "Use only the tables and columns in the schema above. Write the corrected query.")
        return {"question": question, "sql": sql, "tries": tries, "stopped": f"gave up after {max_tries} tries",
                "problems": tries[-1]["problems"], "columns": [], "rows": [], "truncated": False}
    finally:
        conn.close()
