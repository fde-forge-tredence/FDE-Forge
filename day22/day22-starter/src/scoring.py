"""Challenge D: score answers on the client's checks, and work out cost."""
import math

from src.dataset import check_note


def estimate_tokens(text: str) -> int:
    """Rough token count: about 4 characters per token. Given."""
    return math.ceil(len(text) / 4)


def score_answer(answer: str, facts: dict) -> int:
    """D1. Score one answer out of 5: one point for each client check it passes.

    The 5 checks are the 5 problems in check_note (Challenge A). Score = 5 - number of problems.
    """
    # Your code goes here.
    raise NotImplementedError("D1")


def summarize(scores: list[int]) -> dict:
    """D2. Return {"avg": average score rounded to 2 places,
                  "pass_rate": percent of scores equal to 5, rounded to 1 place}."""
    # Your code goes here.
    raise NotImplementedError("D2")


def monthly_cost(prompt_tokens, answer_tokens, calls_per_day, price_in_per_m, price_out_per_m, days=30) -> float:
    """D3. Cost in dollars for `days` days.

    Each call pays prompt_tokens at price_in_per_m and answer_tokens at price_out_per_m
    (prices are dollars per 1 million tokens). Round to 2 places.
    """
    # Your code goes here.
    raise NotImplementedError("D3")
