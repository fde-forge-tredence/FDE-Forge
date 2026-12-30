"""Checkpoint: model card v1 is filled in and matches your own results."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / "docs" / "model_card.md"
METRICS = ROOT / "results" / "metrics.json"
HEADINGS = ["Intended use", "Data", "Metric and why", "Results", "Drivers", "Limits"]


def test_mc1_card_has_every_section_filled():
    text = CARD.read_text(encoding="utf-8")
    for h in HEADINGS:
        assert f"## {h}" in text, f"missing section: {h}"
    assert "TODO" not in text, "the card still has TODO lines"


def test_mc2_card_numbers_match_your_run():
    assert METRICS.exists(), "run: python -m scripts.challenge_run"
    m = json.loads(METRICS.read_text())["models"]
    text = CARD.read_text(encoding="utf-8")
    for name in ("baseline", "guided", "challenge"):
        assert f"{m[name]['rmspe']:.2f}" in text, f"{name} RMSPE {m[name]['rmspe']:.2f} not in the card"


def test_mc3_card_names_top_driver():
    data = json.loads(METRICS.read_text())
    top = data["top_drivers"][0]["feature"]
    assert top in CARD.read_text(encoding="utf-8")
