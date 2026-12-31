"""Day 21, Challenge B: schema grounding, and one generated query.

Stages Q2 Ground -> Q3 Generate -> Q4 Extract -> Q5 Run.
A model that has never seen the database guesses table and column names. Grounding means the
prompt carries the real schema: every table, every column, its type, its allowed values and what
it means. The card is built from the database itself, so it can never list a column that is not there.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from t2s.model import DB_PATH
from t2s.standin import generate

NOTES_PATH = Path("config/sql_notes.json")
PROMPT_PATH = Path("prompts/sql_generate.md")
MAX_VALUES = 6


def load_notes(path: Path = NOTES_PATH) -> dict:
    """Given. The client's notes: {"tables": {...}, "columns": {...}}."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------- Challenge B ----------

def schema_card(conn: sqlite3.Connection, notes: dict | None = None) -> str:
    """B1. The schema card: what the model is told about the database."""
    notes = load_notes() if notes is None else notes
    objects = conn.execute(
        "SELECT type, name FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
        "ORDER BY CASE type WHEN 'table' THEN 0 ELSE 1 END, name"
    ).fetchall()
    lines = []
    for kind, name in objects:
        rows = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        head = f"{kind.upper()} {name} ({rows} rows)"
        note = notes.get("tables", {}).get(name)
        lines.append(f"{head}: {note}" if note else head)
        for _, col, ctype, *_ in conn.execute(f'PRAGMA table_info("{name}")').fetchall():
            parts = [f"  {col} {ctype or 'ANY'}"]
            col_note = notes.get("columns", {}).get(col)
            if col_note:
                parts.append(col_note)
            if col == "Date":
                lo, hi = conn.execute(f'SELECT MIN("{col}"), MAX("{col}") FROM "{name}"').fetchone()
                parts.append(f"range: {lo} to {hi}")
            else:
                values = [v for (v,) in conn.execute(
                    f'SELECT DISTINCT "{col}" FROM "{name}" WHERE "{col}" IS NOT NULL ORDER BY 1 LIMIT {MAX_VALUES + 1}')]
                if 0 < len(values) <= MAX_VALUES:
                    parts.append("values: " + ", ".join(f"'{v}'" if isinstance(v, str) else str(v) for v in values))
            if conn.execute(f'SELECT 1 FROM "{name}" WHERE "{col}" IS NULL LIMIT 1').fetchone():
                parts.append("can be empty")
            lines.append(" | ".join(parts))
    return "\n".join(lines)


def build_sql_prompt(question: str, card: str, template: str) -> str:
    """B2. The prompt: the template with the card and the question filled in."""
    for slot in ("{schema}", "{question}"):
        if slot not in template:
            raise ValueError(f"template has no {slot}")
    return template.replace("{schema}", card).replace("{question}", question.strip())


FENCE = re.compile(r"```[a-zA-Z]*\s*\n(.*?)```", re.DOTALL)


def extract_sql(reply: str) -> str:
    """B3. The SQL inside the model's reply, or "REFUSE"."""
    text = reply.strip()
    if text.upper().startswith("REFUSE"):
        return "REFUSE"
    fenced = FENCE.search(text)
    if fenced:
        text = fenced.group(1).strip()
    return text.rstrip().rstrip(";").strip()


def answer_sql(question: str, db_path: Path = DB_PATH, provider: str = "standin",
               template_path: Path = PROMPT_PATH) -> dict:
    """B4. One question in, rows out: card, prompt, model, SQL, run."""
    from t2s.guard import open_read_only, run_safe

    conn = open_read_only(db_path)
    try:
        card = schema_card(conn)
    finally:
        conn.close()
    prompt = build_sql_prompt(question, card, Path(template_path).read_text(encoding="utf-8"))
    reply = generate(prompt, provider)
    sql = extract_sql(reply)
    result = {"question": question, "prompt": prompt, "reply": reply, "sql": sql,
              "problems": [], "columns": [], "rows": [], "truncated": False}
    if sql == "REFUSE":
        return result
    result.update(run_safe(sql, db_path))
    return result
