"""Challenge: try every chunk size and top-k on the 25 test questions.

Run:  python -m src.tune --embedder minilm
      python -m src.tune --embedder minilm --by-section
      python -m src.tune --embedder minilm --overlap 0
      python -m src.tune --embedder minilm --misses 80 3
Writes results/tuning.csv. UAT-locked: do not edit.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.embedders import get_embedder
from src.pipeline import answer_ranks, build, load_questions
from src.search_lab import estimate_tokens, hit_rate

SIZES = [20, 40, 80, 150, 300]
KS = [1, 3, 5, 10]
MAX_SHARE = 0.25  # a setting may send at most 25% of all chunk tokens per question


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--embedder", default="minilm", choices=["toy", "minilm"])
    parser.add_argument("--by-section", action="store_true", help="cut at ## headings first")
    parser.add_argument("--overlap", type=float, default=0.2, help="overlap as a share of size")
    parser.add_argument("--misses", nargs=2, type=int, metavar=("SIZE", "K"),
                        help="list the questions that miss at this size and k")
    args = parser.parse_args()

    embedder = get_embedder(args.embedder)
    questions = load_questions()
    mode = "split on headings" if args.by_section else "fixed window"
    print(f"embedder={args.embedder}, {mode}, overlap={args.overlap:.0%} of size, "
          f"{len(questions)} questions\n")

    if args.misses:
        size, k = args.misses
        chunks, index = build(embedder, size, int(size * args.overlap), args.by_section)
        ranks = answer_ranks(chunks, index, embedder, questions)
        misses = [(q, r) for q, r in zip(questions, ranks) if r is None or r > k]
        print(f"chunk {size} words, k={k}: {len(misses)} misses")
        for q, r in misses:
            print(f"  {q['id']} rank {r or '>10'}: {q['question']}")
            print(f"       needs: '{q['must_contain']}'")
        return

    header = f"{'size':>4} {'chunks':>6} {'avg tok':>7} | " + " | ".join(f"hit@{k:<2} tok/q" for k in KS)
    print(header)
    print("-" * len(header))
    rows = []
    for size in SIZES:
        chunks, index = build(embedder, size, int(size * args.overlap), args.by_section)
        ranks = answer_ranks(chunks, index, embedder, questions)
        tokens = [estimate_tokens(c["text"]) for c in chunks]
        avg = sum(tokens) / len(tokens)
        cells = []
        for k in KS:
            sent = avg * min(k, len(chunks))
            too_much = sent / sum(tokens) > MAX_SHARE
            rate = hit_rate(ranks, k)
            cells.append(f"{rate:5.0%}{'*' if too_much else ' '} {sent:5.0f}")
            rows.append({"chunk_words": size, "chunks": len(chunks), "k": k, "hit_rate": round(rate, 3),
                         "tokens_per_query": round(sent), "over_25pct": too_much})
        print(f"{size:>4} {len(chunks):>6} {avg:>7.0f} | " + " | ".join(cells))
    print("\n* = sends more than 25% of all the text per question. That is stuffing, not search.")
    Path("results").mkdir(exist_ok=True)
    out = Path("results/tuning.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
