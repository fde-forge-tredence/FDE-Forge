"""Given: structured logs and a trace for every question (Talk 1).

One question = one JSON line in a log file. The line says what happened, how long
each step took, how many tokens it used and what it cost.
Stages today: Log -> Trace -> Monitor -> Alert -> Gate -> Protect -> Roll back
"""
import json
import uuid
from datetime import datetime
from pathlib import Path

from src import assistant, clock

PRICES = json.loads((assistant.ROOT / "config" / "prices.json").read_text(encoding="utf-8"))["models"]

# Every log line has exactly these keys, in this order.
FIELDS = ["ts", "level", "event", "request_id", "question_id", "store", "model", "prompt_version",
          "tokens_in", "tokens_out", "cost_usd", "latency_ms", "spans", "status", "error", "numbers_ok"]


def cost_usd(tokens_in: int, tokens_out: int, model: str) -> float:
    """Cost of one call in US dollars, rounded to 6 decimals.

    tokens_in / 1,000,000 x the model's input_per_mtok
    + tokens_out / 1,000,000 x the model's output_per_mtok.
    Prices come from PRICES[model]. An unknown model raises ValueError.
    """
    if model not in PRICES:
        raise ValueError(f"Unknown model: {model}")
    p = PRICES[model]
    return round(tokens_in / 1_000_000 * p["input_per_mtok"] + tokens_out / 1_000_000 * p["output_per_mtok"], 6)


def make_record(**values) -> dict:
    """Build one log line as a dict.

    The keys are exactly FIELDS, in that order. A key not given gets None.
    level is "ERROR" when status is "error", otherwise "INFO".
    A key that is not in FIELDS raises KeyError, so a typo never reaches the log.
    """
    unknown = set(values) - set(FIELDS)
    if unknown:
        raise KeyError(f"Not a log field: {sorted(unknown)}")
    record = {f: values.get(f) for f in FIELDS}
    record["level"] = "ERROR" if record["status"] == "error" else "INFO"
    return record


def write_jsonl(path, record: dict) -> None:
    """Add the record as ONE line of JSON at the end of the file.

    Create the folder if it is missing. Never overwrite earlier lines.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def timed(spans: list, step: str, fn, *args):
    """Run fn(*args), add {"step": step, "ms": time it took} to spans, return fn's result.

    Read the time with clock.now_ms() before and after the call.
    If fn raises an error, still add the span, then let the error go on.
    """
    start = clock.now_ms()
    try:
        return fn(*args)
    finally:
        spans.append({"step": step, "ms": clock.now_ms() - start})


def ask_logged(q: dict, log_path, ts: str | None = None) -> dict:
    """Answer one golden question, write its log line, return the record.

    q has question_id, store, fact, question. Settings come from assistant.load_config().
    Steps, each wrapped in timed(): "retrieve", "generate", "check".
    A TimeoutError gives status "error", error "TimeoutError", numbers_ok False and no answer.
    Otherwise status is "ok". latency_ms is the sum of the span times.
    ts is the time stamp to log; when it is None, use the current time.
    """
    cfg = assistant.load_config()
    model, version = cfg["model"], cfg["prompt_version"]
    request_id = uuid.uuid4().hex[:12]
    ts = ts or datetime.now().isoformat(timespec="seconds")
    store, fact = int(q["store"]), q["fact"]
    spans = []
    tokens_in = tokens_out = 0
    status, error, numbers_ok = "ok", None, False
    try:
        facts = timed(spans, "retrieve", assistant.retrieve, store, version)
        prompt = assistant.build_prompt(q["question"], facts, version)
        answer, tokens_in, tokens_out = timed(spans, "generate", assistant.generate, prompt, store, fact,
                                              cfg["timeout_ms"])
        numbers_ok = timed(spans, "check", assistant.check_numbers, answer, store, fact)
    except TimeoutError:
        status, error = "error", "TimeoutError"
    record = make_record(ts=ts, event="ask", request_id=request_id, question_id=q["question_id"],
                         store=store, model=model, prompt_version=version, tokens_in=tokens_in,
                         tokens_out=tokens_out, cost_usd=cost_usd(tokens_in, tokens_out, model),
                         latency_ms=sum(s["ms"] for s in spans), spans=spans, status=status,
                         error=error, numbers_ok=numbers_ok)
    write_jsonl(log_path, record)
    return record
