"""Given helpers that join the stages together. UAT-locked: do not edit."""

from __future__ import annotations

import json
from pathlib import Path

from src.search_lab import build_index, chunk_all, first_hit_rank, load_docs, search


def load_questions(path: str = "data/eval/questions.json") -> list[dict]:
    """The 25 test questions: [{"id": "Q01", "question": ..., "must_contain": ...}, ...]"""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build(embedder, size: int, overlap: int, by_section: bool, folder: str = "data/docs"):
    """S1 Load -> S3 Chunk -> S4 Embed -> S5 Index. Returns (chunks, index)."""
    chunks = chunk_all(load_docs(folder), size, overlap, by_section)
    vectors = embedder.embed([c["text"] for c in chunks])
    return chunks, build_index(vectors)


def answer_ranks(chunks, index, embedder, questions, k_max: int = 10) -> list[int | None]:
    """S6 Search -> S7 Measure. Rank of the answer chunk for each question (None if not in top k_max)."""
    return [
        first_hit_rank(search(q["question"], index, chunks, embedder, k=k_max), q["must_contain"])
        for q in questions
    ]
