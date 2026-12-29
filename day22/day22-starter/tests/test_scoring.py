"""Acceptance tests for Challenge D (compare fine-tuned and prompted)."""
from src.scoring import monthly_cost, score_answer, summarize

FACTS = {"pct_change": -12.0}


def test_score_good_and_bad():
    good = "Sales down 12.0% week on week (46,800 to 41,200). Main cause: promo ended. Action: book the next promo."
    assert score_answer(good, FACTS) == 5
    assert score_answer("Hi! Sales went down about 12%.", FACTS) == 2


def test_summarize():
    assert summarize([5, 5, 4, 1]) == {"avg": 3.75, "pass_rate": 50.0}


def test_monthly_cost():
    assert monthly_cost(900, 40, 10_000, 0.50, 1.50) == 153.0
    assert monthly_cost(100, 0, 1000, 1.0, 1.0, days=1) == 0.1
