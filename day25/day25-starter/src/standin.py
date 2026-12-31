"""Given. A stand-in for the LLM, so the day runs with no API key.

It behaves like a real model in the ways that matter for monitoring:
- tokens_in grows with the prompt (about 4 characters = 1 token, as on Day 5),
- time taken grows with tokens in and tokens out,
- it gives up with TimeoutError when a call takes longer than timeout_ms,
- with a very long prompt it sometimes reads the wrong row of a table
  (a known failure of real models with long context).
It does NOT think. It finds the store's line in the prompt and copies the number.
"""
import hashlib
import math
import re

from src import clock

# Stores whose row the stand-in misreads when the prompt holds the whole table.
MISREAD_WHEN_LONG = {76, 155, 216, 412, 544}
LONG_PROMPT_TOKENS = 1000


def count_tokens(text: str) -> int:
    """About 4 characters of English = 1 token. Rounded up (Day 5)."""
    return math.ceil(len(text) / 4)


def _jitter(key: str, top: int) -> int:
    """The same small random-looking number every time for the same key."""
    return int(hashlib.md5(key.encode()).hexdigest()[:6], 16) % top


def generate(prompt: str, store: int, fact: str, timeout_ms: int) -> tuple[str, int, int]:
    """Answer one question. Return (answer text, tokens_in, tokens_out).

    Moves the pretend clock forward by the time the call takes.
    Raises TimeoutError if the call would take longer than timeout_ms.
    """
    tokens_in = count_tokens(prompt)
    lines = re.findall(r"^Store (\d+): .*$", prompt, flags=re.M)
    long_prompt = tokens_in > LONG_PROMPT_TOKENS
    pick = store
    if long_prompt and store in MISREAD_WHEN_LONG:
        stores = [int(s) for s in lines]
        i = stores.index(store) if store in stores else 0
        pick = stores[(i + 1) % len(stores)]           # the row below: a wrong number
    m = re.search(rf"^Store {pick}: .*{fact} (\d+)", prompt, flags=re.M)
    if m is None:
        answer = "I don't know."
    elif fact == "avg_sales":
        answer = f"Store {store} sold on average {m.group(1)} euros a day in July 2015."
    else:
        answer = f"Store {store} had on average {m.group(1)} customers a day in July 2015."
    tokens_out = count_tokens(answer) + 18          # real models add a little extra text
    took = 380 + int(tokens_in * 0.8) + tokens_out * 14 + _jitter(prompt + answer, 420)
    if took > timeout_ms:
        clock.advance(timeout_ms)
        raise TimeoutError(f"model call took more than {timeout_ms} ms")
    clock.advance(took)
    return answer, tokens_in, tokens_out
