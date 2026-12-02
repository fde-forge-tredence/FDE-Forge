"""QA tests for the Day 5 lab. UAT-locked: do not edit.

Run one stage:  python -m pytest -q -k s1
Run all:        python -m pytest -q
"""

import json
from pathlib import Path

import numpy as np
import pytest

from src.embedders import ToyEmbedder
from src.search_lab import (
    build_index,
    chunk_all,
    cosine,
    estimate_tokens,
    first_hit_rank,
    hit_rate,
    is_confident,
    load_docs,
    make_windows,
    search,
)

# ---------------------------------------------------------------- S1 Load


def test_s1_loads_four_docs_in_name_order():
    docs = load_docs("data/docs")
    assert list(docs) == [
        "data_dictionary.md",
        "promo_rules.md",
        "sop_competition_and_reporting.md",
        "sop_store_operations.md",
    ]


def test_s1_text_is_full_document():
    docs = load_docs("data/docs")
    assert docs["promo_rules.md"].startswith("# Promotion Rules 2015")
    assert "Discounts do not stack" in docs["promo_rules.md"]


# ---------------------------------------------------------------- S2 Count tokens


def test_s2_estimate_tokens_rounds_up():
    assert estimate_tokens("") == 0
    assert estimate_tokens("Promo") == 2
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcdefghi") == 3



# ---------------------------------------------------------------- S3 Chunk


def test_s3_windows_with_overlap():
    words = [str(i) for i in range(10)]
    windows = make_windows(words, size=4, overlap=1)
    assert [w[0] for w in windows] == ["0", "3", "6"]
    assert windows[-1] == ["6", "7", "8", "9"]


def test_s3_short_text_and_empty():
    assert make_windows(["a", "b"], size=5, overlap=1) == [["a", "b"]]
    assert make_windows([], size=5, overlap=1) == []


def test_s3_bad_overlap_raises():
    with pytest.raises(ValueError):
        make_windows(["a", "b", "c"], size=3, overlap=3)


def test_s3_chunk_counts_on_real_docs():
    docs = load_docs("data/docs")
    assert len(chunk_all(docs, 80, 15, by_section=True)) == 33
    assert len(chunk_all(docs, 80, 15, by_section=False)) == 17


def test_s3_chunks_carry_title_and_section():
    chunks = chunk_all(load_docs("data/docs"), 80, 15, by_section=True)
    first = chunks[0]
    assert first["source"] == "data_dictionary.md"
    assert first["section"] == "Store"
    assert first["text"].startswith("Data Dictionary: Rossmann sales data > Store: A unique ID")


# ---------------------------------------------------------------- S4 Embed


def test_s4_cosine_basics():
    a = np.array([1.0, 0.0])
    assert cosine(a, np.array([2.0, 0.0])) == pytest.approx(1.0)
    assert cosine(a, np.array([0.0, 3.0])) == pytest.approx(0.0)
    assert cosine(a, np.array([-1.0, 0.0])) == pytest.approx(-1.0)
    assert isinstance(cosine(a, a), float)


def test_s4_cosine_worked_example():
    question = np.array([0.9, 0.1, 0.0, 0.4])
    chunk = np.array([0.8, 0.0, 0.1, 0.6])
    assert cosine(question, chunk) == pytest.approx(0.9649, abs=1e-4)


# ---------------------------------------------------------------- S5 Index


def test_s5_index_holds_every_vector():
    vectors = ToyEmbedder().embed(["promo", "holiday", "staff rota"])
    index = build_index(vectors)
    assert index.ntotal == 3
    assert index.d == 256


# ---------------------------------------------------------------- S6 Search


@pytest.fixture(scope="module")
def toy_search():
    emb = ToyEmbedder()
    chunks = chunk_all(load_docs("data/docs"), 80, 15, by_section=True)
    index = build_index(emb.embed([c["text"] for c in chunks]))
    return emb, chunks, index


def test_s6_search_shape(toy_search):
    emb, chunks, index = toy_search
    hits = search("Who approves Sunday opening?", index, chunks, emb, k=3)
    assert [h["rank"] for h in hits] == [1, 2, 3]
    assert set(hits[0]) == {"rank", "score", "source", "section", "text"}
    assert hits[0]["score"] >= hits[1]["score"] >= hits[2]["score"]


def test_s6_search_finds_sunday_rule(toy_search):
    emb, chunks, index = toy_search
    top = search("Who approves Sunday opening?", index, chunks, emb, k=1)[0]
    assert top["source"] == "sop_store_operations.md"
    assert top["section"] == "Opening hours"


def test_s6_k_larger_than_index(toy_search):
    emb, chunks, index = toy_search
    assert len(search("promo", index, chunks, emb, k=500)) == len(chunks)


# ---------------------------------------------------------------- S7 Measure


def test_s7_first_hit_rank():
    hits = [{"rank": 1, "text": "Stores open at 08:00"}, {"rank": 2, "text": "Discounts do  NOT stack"}]
    assert first_hit_rank(hits, "discounts do not stack") == 2
    assert first_hit_rank(hits, "salary") is None


def test_s7_hit_rate():
    assert hit_rate([1, 3, None, 2], 2) == pytest.approx(0.5)
    assert hit_rate([1, 3, None, 2], 3) == pytest.approx(0.75)
    assert hit_rate([], 3) == 0.0


# ---------------------------------------------------------------- Capstone


def test_c1_is_confident():
    assert is_confident([{"score": 0.62}], 0.4) is True
    assert is_confident([{"score": 0.21}], 0.4) is False
    assert is_confident([], 0.4) is False


def test_c1_config_chosen():
    cfg = json.loads(Path("config/search_config.json").read_text(encoding="utf-8"))
    assert cfg["min_score"] > 0, "set min_score in config/search_config.json"
    assert cfg["overlap_words"] < cfg["chunk_words"]


def test_c1_writeup_filled():
    text = Path("results/writeup.md").read_text(encoding="utf-8")
    assert "TODO" not in text, "fill every TODO line in results/writeup.md"
