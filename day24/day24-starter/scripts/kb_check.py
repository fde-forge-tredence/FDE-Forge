"""Day 24. Given: do not edit. Knowledge-base quality: coverage, freshness, relevance.

  python -m scripts.kb_check            the three checks on the saved store (data/store)
  python -m scripts.kb_check --k 5      relevance with the top 5 instead of the top 3
Build the store first if you have not: python -m scripts.build_store
"""
from __future__ import annotations

import argparse
import os

from gates.kb import INCOMING, coverage, relevance, stale_sources
from rag.baseline import load_golden
from rag.store import load_store


def measure(k: int = 3) -> dict:
    """The three numbers, for the quality gate (scripts/quality_gate.py)."""
    store, questions = load_store(), load_golden()
    incoming = sorted(os.listdir(INCOMING)) if INCOMING.exists() else []
    return {"coverage": coverage(questions, store["chunks"]),
            "stale": stale_sources(store["chunks"], incoming),
            "relevance": relevance(store, questions, k)}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--k", type=int, default=3)
    args = p.parse_args()
    m = measure(args.k)
    c, s, r = m["coverage"], m["stale"], m["relevance"]
    print(f"K1 Coverage:  {c['covered']} of {c['total']} questions have their evidence in the knowledge base ({c['share']:.2f})")
    if c["missing"]:
        print("    missing: " + " ".join(c["missing"]))
    print(f"K2 Freshness: {len(s)} stale document(s)")
    for x in s:
        print(f"    {x['in_kb']} is in the knowledge base, but {x['newer']} is waiting in data/incoming")
    print(f"K3 Relevance: search finds the evidence for {r['found']} of {r['total']} questions in the top {args.k} ({r['share']:.2f})")
    if r["missed"]:
        print("    missed: " + " ".join(r["missed"]))


if __name__ == "__main__":
    main()
