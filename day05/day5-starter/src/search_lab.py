"""Day 5 lab: semantic search over Rossmann store documents.

This is the only Python file you edit.
Each function belongs to one stage of the search pipeline:

    S1 Load -> S2 Count tokens -> S3 Chunk -> S4 Embed -> S5 Index -> S6 Search -> S7 Measure

Replace each `raise NotImplementedError(...)` line with your code.
Run one stage's tests with:  python -m pytest -q -k s1
"""

from __future__ import annotations

import math
import re
from pathlib import Path  # noqa: F401  (you use it in S1)

import faiss
import numpy as np

# ---------------------------------------------------------------- S1 Load


def load_docs(folder: str = "data/docs") -> dict[str, str]:
    """S1. Read every .md file in `folder`.

    Return a dict: file name -> full text, in file-name order.
    Example: {"data_dictionary.md": "# Data Dictionary ...", ...}
    """
    raise NotImplementedError("S1: replace this line with your code")


# ---------------------------------------------------------------- S2 Count tokens


def estimate_tokens(text: str) -> int:
    """Given. Rough token count for English: 1 token is about 4 characters.

    Round UP. Example: "Promo" has 5 characters -> 2 tokens. Empty text -> 0.
    """
    return math.ceil(len(text) / 4)


# ---------------------------------------------------------------- S3 Chunk


def make_windows(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """S3. Cut a list of words into windows of `size` words.

    Each new window starts `size - overlap` words after the last one.
    Stop after the window that reaches the last word.
    Example: 10 words, size 4, overlap 1 -> starts at 0, 3, 6 -> 3 windows.
    No words -> []. If overlap >= size, raise ValueError.
    """
    raise NotImplementedError("S3: replace this line with your code")


def split_sections(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Given. Split a document into (title, [(section heading, section text), ...])."""
    lines = text.strip().splitlines()
    title = lines[0].lstrip("# ").strip()
    sections: list[tuple[str, str]] = []
    for block in re.split(r"\n(?=## )", "\n".join(lines[1:]).strip()):
        block_lines = [line for line in block.strip().splitlines() if line.strip()]
        if not block_lines:
            continue
        if block_lines[0].startswith("## "):
            sections.append((block_lines[0][3:].strip(), " ".join(block_lines[1:])))
        else:
            sections.append(("", " ".join(block_lines)))
    return title, sections


def chunk_doc(name: str, text: str, size: int, overlap: int, by_section: bool = True) -> list[dict]:
    """Given. Turn one document into chunks. Uses your make_windows().

    by_section=True: cut at the ## headings first, then into windows.
    by_section=False: one sliding window over the whole document. Headings become plain words.
    Every chunk starts with "Title > Section:" so it still makes sense on its own.
    """
    title, sections = split_sections(text)
    if not by_section:
        sections = [("(window)", " ".join(f"{h} {t}" for h, t in sections))]
    chunks = []
    for head, body in sections:
        for window in make_windows(body.split(), size, overlap):
            chunks.append(
                {"text": f"{title} > {head}: {' '.join(window)}", "source": name, "section": head}
            )
    return chunks


def chunk_all(docs: dict[str, str], size: int, overlap: int, by_section: bool = True) -> list[dict]:
    """Given. Chunk every document, in file-name order."""
    return [c for name, text in docs.items() for c in chunk_doc(name, text, size, overlap, by_section)]


# ---------------------------------------------------------------- S4 Embed


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    """S4. Cosine similarity of two vectors: dot(a, b) / (length(a) * length(b)).

    Same direction -> 1.0. At right angles -> 0.0. Opposite -> -1.0.
    Return a plain Python float.
    """
    raise NotImplementedError("S4: replace this line with your code")


# ---------------------------------------------------------------- S5 Index


def build_index(vectors: np.ndarray) -> faiss.IndexFlatIP:
    """S5. Put the chunk vectors into a FAISS exact-search index.

    Use faiss.IndexFlatIP (IP = inner product, which is cosine for unit-length vectors).
    The index needs the number of columns (the vector size), then .add(vectors).
    """
    raise NotImplementedError("S5: replace this line with your code")


# ---------------------------------------------------------------- S6 Search


def search(question: str, index, chunks: list[dict], embedder, k: int = 3) -> list[dict]:
    """S6. Return the k chunks closest to the question, best first.

    1. Embed the question with the SAME embedder used for the chunks.
    2. Ask the index for min(k, index.ntotal) results: scores, ids = index.search(qvec, k)
    3. For each result build: {"rank": 1, "score": 0.512, "source": ..., "section": ..., "text": ...}
       rank starts at 1. Round score to 3 decimal places.
    """
    raise NotImplementedError("S6: replace this line with your code")


# ---------------------------------------------------------------- S7 Measure


def first_hit_rank(hits: list[dict], must_contain: str) -> int | None:
    """S7a. Rank of the first hit whose text contains `must_contain`, else None.

    Ignore upper/lower case and extra spaces: compare " ".join(s.split()).lower() on both sides.
    """
    raise NotImplementedError("S7a: replace this line with your code")


def hit_rate(ranks: list[int | None], k: int) -> float:
    """S7b. hit@k: the share of questions whose answer was found at rank k or better.

    Example: ranks [1, 3, None, 2], k=2 -> 2 of 4 -> 0.5. Empty list -> 0.0.
    """
    raise NotImplementedError("S7b: replace this line with your code")


# ---------------------------------------------------------------- Capstone


def is_confident(hits: list[dict], min_score: float) -> bool:
    """C1. True only if there is a top hit and its score is at least `min_score`.

    Search ALWAYS returns k chunks, even for a question the documents cannot answer.
    This check lets the search command say "No good match" instead.
    """
    raise NotImplementedError("C1: replace this line with your code")
