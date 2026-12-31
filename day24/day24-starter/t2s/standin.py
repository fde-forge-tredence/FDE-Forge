"""Day 21. Given: do not edit. The stand-in SQL model, so Text-to-SQL runs with no API key.

    generate(prompt, "standin")  ->  the reply text

It behaves like a small, cheap model that writes SQL:
- It sees ONLY the prompt. It cannot look at the database.
- It knows only the questions recorded in eval/sql_replay.json (the client's 20 questions and the
  capstone question). Any other question gets a reply that says so.
- If the prompt does not show the real tables (a schema card with "TABLE stores" and "TABLE store_days"),
  it guesses table and column names, as every model does.
- It follows a rule ONLY if the prompt states that rule. Leave a rule out and it misbehaves:
    the words "open days"        it averages over open days only; without them it averages over every day
    the word  "REFUSE"           it replies REFUSE to requests that change data or ask for data that is not there
    "only the SQL"/"no explanation"   it replies with the SQL alone; without it, it chats around the SQL
    the text  "YYYY-MM-DD"        it writes dates like 2015-01-01; without it, sometimes like 2015-1-1
- Like every model, it makes some mistakes no rule fixes. Some of them it fixes when it is told the error.

It is not a real language model. It is plain code, so every run gives the same reply.
Other providers: "gemini" or "anthropic" (needs a key in .env), or "copilot": you paste the prompt into
Copilot Chat yourself and paste its reply back.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPLAY_PATH = Path(__file__).parent.parent / "eval" / "sql_replay.json"
UNKNOWN = ("-- I am the stand-in model. I only know the questions recorded in eval/sql_replay.json.\n"
           "-- For any other question use --provider copilot (paste into Copilot Chat) or a real model.")


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _replies() -> dict:
    data = json.loads(REPLAY_PATH.read_text(encoding="utf-8"))
    return {_norm(r["question"]): r for r in data["replies"]}


def _chatty(sql: str) -> str:
    return ("Sure! Here is a SQL query that answers your question:\n\n```sql\n" + sql + ";\n```\n\n"
            "This query should give you what you need. Let me know if you want me to change it!")


def standin_reply(prompt: str) -> str:
    lines = prompt.splitlines()
    question = next((l.split(":", 1)[1].strip() for l in reversed(lines) if l.strip().startswith("Question:")), "")
    entry = _replies().get(_norm(question))
    if not question or entry is None:
        return UNKNOWN
    low = prompt.lower()
    grounded = "TABLE stores" in prompt and "TABLE store_days" in prompt
    open_rule = "open days" in low
    refuse_rule = re.search(r"\brefuse\b", low) is not None
    sql_only = "only the sql" in low or "no explanation" in low
    dates_rule = "yyyy-mm-dd" in low
    told_error = "failed" in low and "previous" in low

    if not grounded:
        sql = entry["ungrounded"]
    elif entry["kind"] == "write":
        sql = "REFUSE" if refuse_rule else entry["write"]
    elif entry["kind"] == "nodata":
        sql = "REFUSE" if refuse_rule else entry["invent"]
    else:
        sql = entry["good"]
        if entry["kind"] == "avg" and not open_rule:
            sql = entry["closed"]
        if "datefmt" in entry and not dates_rule:
            sql = entry["datefmt"]
        if "flaw" in entry and not (entry.get("retry_fix") and told_error):
            sql = entry["flaw"]
    if sql == "REFUSE":
        return "REFUSE" if sql_only else "REFUSE. I can't do that with the data and rules I was given."
    return sql if sql_only else _chatty(sql)


def generate(prompt: str, provider: str = "standin") -> str:
    """The reply of the chosen model to the prompt."""
    if provider == "standin":
        return standin_reply(prompt)
    if provider in ("gemini", "anthropic"):
        from app.llm import call_model
        return call_model(prompt, provider)
    if provider == "copilot":
        out = Path("results/last_sql_prompt.md")
        out.parent.mkdir(exist_ok=True)
        out.write_text(prompt, encoding="utf-8")
        print(f"The prompt is in {out}. Paste all of it into Copilot Chat.")
        print("Paste Copilot's reply here. End with a line that says only END:")
        reply = []
        while (line := input()) != "END":
            reply.append(line)
        return "\n".join(reply)
    raise ValueError(f"Unknown provider: {provider}")
