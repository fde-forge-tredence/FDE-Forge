"""Day 21. Given: do not edit. Ask one question and see every stage of Text-to-SQL.

  python -m scripts.ask_sql "How many stores are there of each store type?"
  python -m scripts.ask_sql --show-prompt "..."        also print the prompt the model got
  python -m scripts.ask_sql --agent "..."              Talk 4: retry on schema errors, up to 3 tries
  python -m scripts.ask_sql --provider copilot "..."   you are the go-between: paste into Copilot Chat
  python -m scripts.ask_sql --provider gemini "..."    a real model (needs GEMINI_API_KEY in .env)
"""
from __future__ import annotations

import argparse

from t2s.agent import agent_answer
from t2s.ground import answer_sql


def show_rows(r: dict) -> None:
    if r["columns"]:
        print("  " + " | ".join(r["columns"]))
        for row in r["rows"][:10]:
            print("  " + " | ".join("" if v is None else str(v) for v in row))
        more = len(r["rows"]) - 10
        if more > 0 or r["truncated"]:
            print(f"  ... {max(more, 0)} more rows shown by the API" + (", and more cut at the row limit" if r["truncated"] else ""))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--provider", default="standin", choices=["standin", "copilot", "gemini", "anthropic"])
    p.add_argument("--agent", action="store_true")
    p.add_argument("--show-prompt", action="store_true")
    args = p.parse_args()
    print(f"> {args.question}")
    if args.agent:
        r = agent_answer(args.question, provider=args.provider)
        for t in r["tries"]:
            print(f"Try {t['try']}: {t['sql']}")
            print("  Check: " + ("OK" if not t["problems"] else "; ".join(t["problems"])))
        print(f"Agent: {r['stopped']}")
        show_rows(r)
        return
    r = answer_sql(args.question, provider=args.provider)
    if args.show_prompt:
        print("Q3 Prompt:")
        print("  " + r["prompt"].replace("\n", "\n  "))
    print("Q3 Reply:")
    print("  " + r["reply"].strip().replace("\n", "\n  "))
    print(f"Q4 SQL: {r['sql']}")
    if r["sql"] == "REFUSE":
        print("Q5 Run: refused, nothing run")
        return
    print("Q5 Run: " + ("OK" if not r["problems"] else "; ".join(r["problems"])))
    show_rows(r)


if __name__ == "__main__":
    main()
