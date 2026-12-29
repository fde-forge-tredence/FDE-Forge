"""Challenge D live run: ask gpt-4.1-mini on Azure for the base and prompted answers.

    python -m src.ask_api                      # writes runs/api/
    python -m src.compare runs/api

Needs on the VM (read from environment variables, never written in code):
    AZURE_OPENAI_ENDPOINT     for example https://<your-resource>.openai.azure.com/
    AZURE_OPENAI_API_KEY
    AZURE_OPENAI_DEPLOYMENT   the deployment name of gpt-4.1-mini (default: gpt-4.1-mini)
    AZURE_OPENAI_API_VERSION  optional (default: 2024-10-21)
The fine-tuned answers are copied from the QLoRA run (runs/live if it exists, else runs/sample).
No key? Use the sample run instead: python -m src.compare runs/sample
"""
import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

from src.dataset import load_notes, load_sales, week_facts
from src.prompts import LONG_SYSTEM, SHORT_SYSTEM, user_prompt

SYSTEMS = {"base": SHORT_SYSTEM, "prompted": LONG_SYSTEM}


def make_client():
    missing = [v for v in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY") if not os.environ.get(v)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}. Use the sample run instead: python -m src.compare runs/sample")
    from openai import AzureOpenAI  # pip install openai
    return AzureOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
    )


def ask(client, deployment, system, question, tries=3):
    for i in range(tries):
        try:
            r = client.chat.completions.create(
                model=deployment, temperature=0, max_tokens=150,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": question}],
            )
            return r.choices[0].message.content.strip(), r.usage.prompt_tokens, r.usage.completion_tokens
        except Exception as e:  # rate limit or a network blip: wait and try again
            if i == tries - 1:
                raise
            print(f"  retry after error: {type(e).__name__}")
            time.sleep(5 * (i + 1))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="runs/api")
    p.add_argument("--finetuned", default="runs/live" if Path("runs/live").exists() else "runs/sample")
    a = p.parse_args()
    client = make_client()
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4.1-mini")
    sales = load_sales("data/raw/train_eda.csv")
    test = load_notes("data/curated/test.jsonl")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for m, system in SYSTEMS.items():
        rows = []
        for n, t in enumerate(test, 1):
            f = week_facts(sales, t["store"], t["week_start"])
            text, p_tok, a_tok = ask(client, deployment, system, user_prompt(f))
            rows.append({"store": t["store"], "week_start": t["week_start"], "answer": text,
                         "prompt_tokens": p_tok, "answer_tokens": a_tok})
            print(f"{m}: {n}/{len(test)}", end="\r")
        with open(out / f"answers_{m}.jsonl", "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in rows)
        print(f"{m}: {len(rows)} answers written")
    shutil.copy(Path(a.finetuned) / "answers_finetuned.jsonl", out / "answers_finetuned.jsonl")
    info = {"source": f"base and prompted: {deployment} on Azure, live; finetuned: copied from {a.finetuned}",
            "models": {"base": {"system": SHORT_SYSTEM}, "prompted": {"system": LONG_SYSTEM},
                       "finetuned": {"system": SHORT_SYSTEM}}}
    json.dump(info, open(out / "run_info.json", "w"), indent=2)
    print(f"Wrote {out}/. Next: python -m src.compare {out}")


if __name__ == "__main__":
    main()
