"""Run Challenge D end to end: python -m src.compare runs/sample"""
import json
import sys
from pathlib import Path

from src.dataset import load_notes, load_sales, week_facts
from src.prompts import user_prompt
from src.scoring import estimate_tokens, monthly_cost, score_answer, summarize

MODELS = ["base", "prompted", "finetuned"]


def main(run_dir: str) -> None:
    run = Path(run_dir)
    info = json.load(open(run / "run_info.json"))
    costs = json.load(open("config/costs.json"))
    sales = load_sales("data/raw/train_eda.csv")
    test = load_notes("data/curated/test.jsonl")
    facts = {(t["store"], t["week_start"]): week_facts(sales, t["store"], t["week_start"]) for t in test}
    print(f"Run: {info['source']} ({len(test)} test store-weeks)")
    print(f"{'Model':<10} {'Avg /5':>6} {'All 5':>6} {'Prompt tok':>10} {'Answer tok':>10} {'$/month':>8} {'Build h':>7} {'One-off $':>9}")
    for m in MODELS:
        answers = {(a["store"], a["week_start"]): a["answer"] for a in load_notes(run / f"answers_{m}.jsonl")}
        scores = [score_answer(answers[k], f) for k, f in facts.items()]
        summ = summarize(scores)
        system = info["models"][m]["system"]
        rows = load_notes(run / f"answers_{m}.jsonl")
        if all("prompt_tokens" in r for r in rows):  # live run: token counts measured by the API
            p_tok = round(sum(r["prompt_tokens"] for r in rows) / len(rows))
            a_tok = round(sum(r["answer_tokens"] for r in rows) / len(rows))
        else:  # sample run: estimated, about 4 characters per token
            p_tok = round(sum(estimate_tokens(system + user_prompt(f)) for f in facts.values()) / len(facts))
            a_tok = round(sum(estimate_tokens(answers[k]) for k in facts) / len(facts))
        cost = monthly_cost(p_tok, a_tok, costs["calls_per_day"], costs["price_in_per_m"], costs["price_out_per_m"])
        print(f"{m:<10} {summ['avg']:>6.2f} {summ['pass_rate']:>5.1f}% {p_tok:>10} {a_tok:>10} {cost:>8.2f}"
              f" {costs['build_hours'][m]:>7} {costs['one_off_usd'][m]:>9}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "runs/sample")
