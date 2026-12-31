"""Day 24, Challenge 2: quality gates. A change may merge only if the answers are still good enough.

Tests prove the code does what we wrote. A quality gate proves the ANSWERS are still good: it measures
the RAG assistant, the Text-to-SQL assistant and the knowledge base, compares each number with a limit
the client agreed, and fails the build when a "fail" limit is broken. A "warn" limit is reported only.
"""
from __future__ import annotations

import json
from pathlib import Path

RULES_PATH = Path("config/gates.json")


def load_rules(path: Path = RULES_PATH) -> dict:
    """Given. {gate name: {"min" or "max": number, "level": "fail" or "warn", "why": text}}."""
    return json.loads(Path(path).read_text(encoding="utf-8"))["gates"]


# ---------- Challenge 2 ----------

def check(name: str, value, rule: dict) -> dict:
    """One gate. Compare one measured value with its rule."""
    # CH2A: your code goes here
    raise NotImplementedError("CH2A")


def run_gates(measures: dict, rules: dict) -> list[dict]:
    """Every gate in rules, in the order of rules."""
    # CH2B: your code goes here
    raise NotImplementedError("CH2B")


def verdict(results: list[dict]) -> tuple[str, int]:
    """The build's answer, and the exit code CI reads."""
    # CH2C: your code goes here
    raise NotImplementedError("CH2C")
