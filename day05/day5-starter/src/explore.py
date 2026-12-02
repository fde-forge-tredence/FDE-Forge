"""Guided lab B: compare sentences with cosine similarity, and see the traps.

Run:  python -m src.explore --embedder minilm
      python -m src.explore --embedder toy
UAT-locked: do not edit.
"""

from __future__ import annotations

import argparse

from src.embedders import get_embedder
from src.search_lab import cosine

PAIRS = [
    ("P1 question vs the rule",
     "Can I run a promotion on a public holiday?",
     "A store must not run a store-level Promo on a state holiday unless the regional manager approves it"),
    ("P2 question vs unrelated rule",
     "Can I run a promotion on a public holiday?",
     "Tills are counted at closing by two staff members"),
    ("P3 same meaning, new words",
     "Who do I tell when a rival shop opens nearby?",
     "Report a new competitor to the regional analyst within one week"),
    ("P4 negation trap",
     "Promo days lifted sales",
     "Promo days did not lift sales"),
    ("P5 store ID trap",
     "Sales of store 1017 last week",
     "Sales of store 1071 last week"),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--embedder", default="minilm", choices=["toy", "minilm"])
    args = parser.parse_args()
    embedder = get_embedder(args.embedder)
    print(f"embedder: {args.embedder}, {embedder.dim} numbers per text\n")
    for label, a, b in PAIRS:
        va, vb = embedder.embed([a, b])
        print(f"{label:32} cosine = {cosine(va, vb):.3f}")
        print(f"   A: {a}\n   B: {b}")


if __name__ == "__main__":
    main()
