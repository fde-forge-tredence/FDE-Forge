"""Guided lab C and the capstone: ask the store documents a question.

Run:  python -m src.search "Can I run a promo on a public holiday?"
      python -m src.search "..." --embedder toy
Settings come from config/search_config.json.
UAT-locked: do not edit.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import faiss

from src.embedders import get_embedder
from src.pipeline import build
from src.search_lab import estimate_tokens, is_confident, search

CONFIG = Path("config/search_config.json")


def main() -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--embedder", default=cfg["embedder"], choices=["toy", "minilm"])
    args = parser.parse_args()

    embedder = get_embedder(args.embedder)
    chunks, index = build(embedder, cfg["chunk_words"], cfg["overlap_words"], cfg["split_on_headings"])
    Path("artifacts").mkdir(exist_ok=True)
    faiss.write_index(index, "artifacts/sop.faiss")
    Path("artifacts/sop_chunks.json").write_text(json.dumps(chunks, indent=1), encoding="utf-8")

    hits = search(args.question, index, chunks, embedder, k=cfg["top_k"])
    print(f"Q: {args.question}")
    print(
        f"settings: embedder={args.embedder}, chunk={cfg['chunk_words']} words, "
        f"overlap={cfg['overlap_words']}, headings={cfg['split_on_headings']}, "
        f"k={cfg['top_k']}, min_score={cfg['min_score']}  ({len(chunks)} chunks in the index)"
    )
    if cfg["min_score"] > 0 and not is_confident(hits, cfg["min_score"]):
        top = hits[0]["score"] if hits else 0.0
        print(f"No good match in the store documents (top score {top:.3f} < {cfg['min_score']}).")
        return
    for h in hits:
        print(f"{h['rank']}. {h['score']:.3f}  [{h['source']} > {h['section']}]")
        print(f"   {h['text'][:150]}")
    sent = sum(estimate_tokens(h["text"]) for h in hits)
    print(f"tokens an LLM would receive (estimate): {sent}")


if __name__ == "__main__":
    main()
