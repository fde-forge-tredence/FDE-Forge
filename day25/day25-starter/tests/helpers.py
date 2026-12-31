import json

GOLD = {"question_id": "G01", "store": 1, "fact": "avg_sales",
        "question": "What were store 1's average daily sales in July 2015?"}


def rec(**kw):
    """A log line for tests. Defaults: one ok, right answer."""
    base = {"ts": "2026-12-31T10:00:00", "level": "INFO", "event": "ask", "request_id": "r1", "question_id": "G01",
            "store": 1, "model": "gpt-4.1-mini", "prompt_version": "v1", "tokens_in": 100, "tokens_out": 30,
            "cost_usd": 0.0005, "latency_ms": 1000, "spans": [], "status": "ok", "error": None, "numbers_ok": True}
    base.update(kw)
    return base


def write(path, records, extra_lines=()):
    lines = [json.dumps(r) for r in records] + list(extra_lines)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
