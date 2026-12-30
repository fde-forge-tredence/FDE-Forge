"""Predictive + generative: the forecast gives the numbers, the LLM writes the answer.

Run:  python -m scripts.ask_forecast            (live gpt-4.1-mini if the VM key is set)
      python -m scripts.ask_forecast --no-llm   (no key: plain answer from the same numbers)
Costs well under 1 cent per run (about 400 tokens in, 200 out).
"""
import argparse
import json

from src import llm
from src.data import RESULTS

QUESTION = "Which of my stores should I focus on this week, and why?"
SYSTEM = ("You are a retail analyst for a store chain. Answer only from the facts given. "
          "Quote the numbers you use. If the facts do not answer the question, say so. "
          "Use at most 5 short sentences.")


def build_facts(data: dict, n: int = 3) -> tuple[list, str]:
    stores = sorted(data["stores"], key=lambda s: s["change_pct"])[:n]
    facts = "\n".join(
        f"- Store {s['store']}: forecast {s['forecast_week']:,.0f} euros, "
        f"last 4 weeks average {s['avg_last_4_weeks']:,.0f} ({s['change_pct']:+.1f}%), "
        f"promo days next week {s['promo_days_next_week']:.0f} "
        f"(last 4 weeks: {s['promo_days_last_4_weeks']:.0f})" for s in stores)
    return stores, f"Facts (forecast for {data['week']}, {data['model']} model):\n{facts}"


def plain_answer(stores: list) -> str:
    return "\n".join(
        f"Store {s['store']}: forecast {s['change_pct']:+.1f}% against its last 4 weeks. "
        f"Promo days: {s['promo_days_next_week']:.0f} next week, "
        f"{s['promo_days_last_4_weeks']:.0f} in the last 4 weeks." for s in stores)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--question", default=QUESTION)
    p.add_argument("--no-llm", action="store_true")
    a = p.parse_args()
    data = json.loads((RESULTS / "forecast_next_week.json").read_text())
    stores, facts = build_facts(data)
    user = f"{facts}\n\nQuestion: {a.question}"
    print("=== Grounded prompt ===")
    print(f"[system] {SYSTEM}\n[user] {user}")
    if a.no_llm or not llm.has_key():
        if not a.no_llm:
            print("\n(No AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_API_KEY found, so no LLM call.)")
        print("\n=== Answer without an LLM (same facts) ===")
        print(plain_answer(stores))
        return
    r = llm.ask(SYSTEM, user)
    print("\n=== gpt-4.1-mini answer ===")
    print(r["text"])
    print(f"\n(tokens: {r['prompt_tokens']} in, {r['answer_tokens']} out)")
    out = {"question": a.question, "facts": facts, "answer": r["text"],
           "prompt_tokens": r["prompt_tokens"], "answer_tokens": r["answer_tokens"]}
    (RESULTS / "assistant_answer.json").write_text(json.dumps(out, indent=2))
    print(f"Saved {RESULTS / 'assistant_answer.json'}")


if __name__ == "__main__":
    main()
