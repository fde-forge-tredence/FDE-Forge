"""Day 24. Given: do not edit. Is the knowledge base good enough to answer from?

Three checks, one per quality the client cares about:
    K1 Coverage   does the knowledge base hold the evidence for every question we promise to answer?
    K2 Freshness  is any document in it older than a version the client has already sent us?
    K3 Relevance  does search actually bring that evidence back, in the top k?
A model can only be as good as what it is given. These checks run before any model is called.
"""
from __future__ import annotations

import re
from pathlib import Path

from rag.store import retrieve
from rag.versions import family, version_key

INCOMING = Path("data/incoming")
NAME_VERSION = re.compile(r"_(v?\d+(?:\.\d+)*)$")


def version_of(name: str) -> str | None:
    """Given. The version written at the end of a file name, or None.

    "sop_store_operations_v4.3.txt" -> "v4.3"   "promo_rules_2015.md" -> "2015"   "kpi_definitions.md" -> None
    """
    m = NAME_VERSION.search(name.rsplit(".", 1)[0])
    return m.group(1) if m else None


SALES_SOURCE = "train_eda.csv"


def doc_evidence(question: dict) -> list[tuple[str, str]]:
    """Given. The (source, section) pairs a question expects from the DOCUMENTS.

    Evidence from the sales table (source "train_eda.csv") is worked out from the data at question
    time, so it is never in the knowledge base. It is left out here.
    """
    return [(x["source"], x["section"]) for x in question["expect"] if x["source"] != SALES_SOURCE]


def kb_questions(questions: list[dict]) -> list[dict]:
    """Given. The golden questions the knowledge base must serve: kind "answer", with document evidence."""
    return [q for q in questions if q["kind"] == "answer" and doc_evidence(q)]


# ---------- The three checks (used by scripts/quality_gate.py) ----------

def coverage(questions: list[dict], chunks: list[dict]) -> dict:
    """K1 Coverage. Which knowledge-base questions have ALL their expected evidence somewhere in the chunks?

    Use only kb_questions(questions). A question is covered when every pair in doc_evidence(question)
    matches the source and section of at least one chunk.
    Return {"covered": int, "total": int, "share": covered / total rounded to 2, "missing": [ids, in order]}.
    """
    have = {(c["source"], c["section"]) for c in chunks}
    asked = kb_questions(questions)
    missing = [q["id"] for q in asked if not all(pair in have for pair in doc_evidence(q))]
    covered = len(asked) - len(missing)
    return {"covered": covered, "total": len(asked),
            "share": round(covered / len(asked), 2) if asked else 0.0, "missing": missing}


def stale_sources(chunks: list[dict], incoming: list[str]) -> list[dict]:
    """K2 Freshness. Sources in the knowledge base that have a newer version waiting in incoming.

    incoming is a list of file names. Compare files of the same family (family()) by version_key()
    of version_of(name). Return one {"in_kb": source, "newer": incoming name} per stale source,
    sorted by in_kb. If several newer files wait for one source, name the newest. Sources or files
    with no version are never stale.
    """
    newest: dict[str, str] = {}
    for name in incoming:
        v = version_of(name)
        if v is None:
            continue
        fam = family(name)
        if fam not in newest or version_key(v) > version_key(version_of(newest[fam])):
            newest[fam] = name
    stale = []
    for source in sorted({c["source"] for c in chunks}):
        v = version_of(source)
        new = newest.get(family(source))
        if v is not None and new is not None and version_key(version_of(new)) > version_key(v):
            stale.append({"in_kb": source, "newer": new})
    return stale


def relevance(store: dict, questions: list[dict], k: int = 3) -> dict:
    """K3 Relevance. For how many knowledge-base questions does search find ALL the expected evidence?

    For each of kb_questions(questions), run retrieve(store, question text, k). The question is found
    when every pair in doc_evidence(question) is in the results (same source and section).
    Return {"found": int, "total": int, "share": found / total rounded to 2, "missed": [ids, in order]}.
    """
    asked = kb_questions(questions)
    missed = []
    for q in asked:
        got = {(c["source"], c["section"]) for c in retrieve(store, q["question"], k)}
        if not all(pair in got for pair in doc_evidence(q)):
            missed.append(q["id"])
    found = len(asked) - len(missed)
    return {"found": found, "total": len(asked),
            "share": round(found / len(asked), 2) if asked else 0.0, "missed": missed}
