"""Day 24: acceptance tests for gates/kb.py (given, used by the quality gate). Given: do not edit."""
from gates.kb import coverage, relevance, stale_sources, version_of
from rag.baseline import load_golden
from rag.store import build_store
import json
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def kb_store():
    """The knowledge base, built from data/chunks/chunks.jsonl the same way python -m scripts.build_store does."""
    lines = Path("data/chunks/chunks.jsonl").read_text(encoding="utf-8").splitlines()
    return build_store([json.loads(l) for l in lines if l.strip()])


def chunk(source, section, text="Some rule text."):
    return {"source": source, "section": section, "text": text, "cite": f"{source} > {section}",
            "doc_type": "rules", "version": version_of(source)}


QUESTIONS = [
    {"id": "X1", "kind": "answer", "question": "q1", "expect": [{"source": "a.md", "section": "One"}]},
    {"id": "X2", "kind": "answer", "question": "q2", "expect": [{"source": "a.md", "section": "One"},
                                                                {"source": "b_v2.txt", "section": "Two"}]},
    {"id": "X3", "kind": "answer", "question": "q3", "expect": [{"source": "train_eda.csv", "section": "Store 1, 2015-07"}]},
    {"id": "X4", "kind": "refuse", "question": "q4", "expect": []},
    {"id": "X5", "kind": "answer", "question": "q5", "expect": [{"source": "c.md", "section": "Three"}]},
]


def test_k1_coverage_counts_questions_with_all_their_evidence():
    got = coverage(QUESTIONS, [chunk("a.md", "One"), chunk("b_v2.txt", "Two")])
    assert got == {"covered": 2, "total": 3, "share": 0.67, "missing": ["X5"]}


def test_k1_coverage_needs_every_piece_of_evidence():
    got = coverage(QUESTIONS, [chunk("a.md", "One"), chunk("c.md", "Three"), chunk("b_v2.txt", "Other")])
    assert got["missing"] == ["X2"] and got["covered"] == 2


def test_k1_coverage_on_the_real_knowledge_base(kb_store):
    got = coverage(load_golden(), kb_store["chunks"])
    assert (got["covered"], got["total"], got["missing"]) == (38, 38, [])


def test_k2_stale_finds_the_newer_version():
    chunks = [chunk("sop_v4.2.txt", "A"), chunk("sop_v4.2.txt", "B"), chunk("rules_2015.md", "C"), chunk("kpi.md", "D")]
    got = stale_sources(chunks, ["sop_v4.10.txt", "sop_v4.3.txt", "rules_2014.md", "kpi.md", "notes.txt"])
    assert got == [{"in_kb": "sop_v4.2.txt", "newer": "sop_v4.10.txt"}]


def test_k2_nothing_stale_when_incoming_is_older_or_empty():
    chunks = [chunk("sop_v6.1.txt", "A")]
    assert stale_sources(chunks, ["sop_v5.9.txt"]) == []
    assert stale_sources(chunks, []) == []


def test_k2_stale_on_the_real_folders(kb_store):
    import os
    got = stale_sources(kb_store["chunks"], sorted(os.listdir("data/incoming")))
    assert got == [{"in_kb": "sop_store_operations_v4.2.txt", "newer": "sop_store_operations_v4.3.txt"}]


def test_k3_relevance_on_a_tiny_store():
    store = build_store([chunk("a.md", "One", "Promo days are set by the regional office."),
                         chunk("c.md", "Three", "Tills are counted at closing by two staff.")])
    qs = [{"id": "Y1", "kind": "answer", "question": "Who sets promo days?", "expect": [{"source": "a.md", "section": "One"}]},
          {"id": "Y2", "kind": "answer", "question": "Who counts the tills?", "expect": [{"source": "c.md", "section": "Three"}]}]
    assert relevance(store, qs, k=1) == {"found": 2, "total": 2, "share": 1.0, "missed": []}


def test_k3_relevance_on_the_real_knowledge_base(kb_store):
    got = relevance(kb_store, load_golden(), k=3)
    assert (got["found"], got["total"], got["share"], got["missed"]) == (35, 38, 0.92, ["G11", "G18", "G25"])
