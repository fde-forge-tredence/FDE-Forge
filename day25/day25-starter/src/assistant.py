"""Given. The store assistant's three steps: retrieve -> generate -> check.

You do not change this file. src/logs.py wraps these steps with logs and a trace.
The model is the stand-in (same numbers on every laptop) unless LIVE is True:
then generate() calls gpt-4.1-mini on Azure (src/llm.py). Only scripts.run_golden --live sets it.
"""
import json
import re
from pathlib import Path

import pandas as pd

from src import clock, llm, standin

ROOT = Path(__file__).resolve().parent.parent
FACTS = pd.read_csv(ROOT / "data" / "store_facts.csv")
LIVE = False   # True = call gpt-4.1-mini (src/llm.py). Tests and the eval gate always use the stand-in.


def load_config() -> dict:
    """The app settings: model, prompt_version and timeout_ms (config/app.json)."""
    return json.loads((ROOT / "config" / "app.json").read_text(encoding="utf-8"))


def fact_line(row) -> str:
    return (f"Store {row.Store}: StoreType {row.StoreType}, avg_sales {row.avg_sales}, "
            f"avg_customers {row.avg_customers}, open_days {row.open_days}")


def retrieve(store: int, prompt_version: str) -> str:
    """Step 1: find the facts. v1 sends one store's line; v2 sends the whole table."""
    clock.advance(25 + store % 30)                     # a database lookup takes a little time
    rows = FACTS if prompt_version == "v2" else FACTS[FACTS.Store == store]
    return "\n".join(fact_line(r) for r in rows.itertuples())


def build_prompt(question: str, facts: str, prompt_version: str) -> str:
    template = (ROOT / "prompts" / f"answer_{prompt_version}.md").read_text(encoding="utf-8")
    return template.format(facts=facts, question=question)


def generate(prompt: str, store: int, fact: str, timeout_ms: int):
    """Step 2: call the model. Returns (answer, tokens_in, tokens_out)."""
    if LIVE:
        return llm.generate(prompt, timeout_ms)
    return standin.generate(prompt, store, fact, timeout_ms)


def check_numbers(answer: str, store: int, fact: str) -> bool:
    """Step 3: is the number in the answer the true number for this store?"""
    clock.advance(2)
    true = int(FACTS.loc[FACTS.Store == store, fact].iloc[0])
    plain = re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", answer)    # a real model may write 4,759
    found = [int(x) for x in re.findall(r"\b\d{2,}\b", plain) if int(x) != store and x != "2015"]
    return found == [true]
