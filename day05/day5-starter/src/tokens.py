"""Talk 1 demo and Lab B warm-up: how many tokens are our documents?

Run:  python -m src.tokens --bpe   (Talk 1: watch BPE merge pieces on a tiny example)
      python -m src.tokens         (Lab B, step B0: token count per document)
UAT-locked: do not edit.
"""

from __future__ import annotations

import argparse
from collections import Counter

from src.search_lab import estimate_tokens, load_docs

QUESTION_TOKENS = 30      # a typical store manager question
TOP3_TOKENS = 3 * 150     # 3 chunks of about 100 words each


def tiktoken_counter():
    """OpenAI's o200k tokenizer, if it is installed and can download its vocabulary file."""
    try:
        import tiktoken

        enc = tiktoken.get_encoding("o200k_base")
        return lambda text: len(enc.encode(text))
    except Exception:  # noqa: BLE001  no internet or not installed
        return None


def show_tokens() -> None:
    docs = load_docs()
    tik = tiktoken_counter()
    print(f"{'document':36} {'words':>6} {'chars':>6} {'est tokens':>10} {'tiktoken':>9}")
    total_est = total_tik = 0
    for name, text in docs.items():
        est = estimate_tokens(text)
        total_est += est
        tik_count = tik(text) if tik else None
        total_tik += tik_count or 0
        tik_str = str(tik_count) if tik else "n/a"
        print(f"{name:36} {len(text.split()):6} {len(text):6} {est:10} {tik_str:>9}")
    print(f"{'TOTAL':36} {'':6} {'':6} {total_est:10} {total_tik if tik else 'n/a':>9}")

    print("\nTokens sent to the model per question (input only)")
    print(f"  A. send all 4 documents : {total_est + QUESTION_TOKENS:>6,} tokens")
    print(f"  B. send top 3 chunks    : {TOP3_TOKENS + QUESTION_TOKENS:>6,} tokens")


def most_frequent_pair(pieces: list[str]) -> tuple[str, str] | None:
    """One BPE step: the pair of neighbours that appears most often (first one on a tie)."""
    pairs = list(zip(pieces, pieces[1:]))
    if not pairs:
        return None
    counts = Counter(pairs)
    best = max(counts.values())
    return next(p for p in pairs if counts[p] == best)


def merge_pair(pieces: list[str], pair: tuple[str, str]) -> list[str]:
    """Join every place where `pair` appears side by side into one piece."""
    out, i = [], 0
    while i < len(pieces):
        if i + 1 < len(pieces) and (pieces[i], pieces[i + 1]) == pair:
            out.append(pieces[i] + pieces[i + 1])
            i += 2
        else:
            out.append(pieces[i])
            i += 1
    return out


def show_bpe(text: str = "low lower lowest newer newest", merges: int = 6) -> None:
    pieces = list(text.replace(" ", "_"))
    print(f"start      {len(pieces):2} pieces: {' '.join(pieces)}")
    for step in range(1, merges + 1):
        pair = most_frequent_pair(pieces)
        if pair is None:
            break
        pieces = merge_pair(pieces, pair)
        print(f"merge {step}: {pair[0]}+{pair[1]:<4} {len(pieces):2} pieces: {' '.join(pieces)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bpe", action="store_true", help="show BPE merges on a tiny example")
    args = parser.parse_args()
    show_bpe() if args.bpe else show_tokens()


if __name__ == "__main__":
    main()
