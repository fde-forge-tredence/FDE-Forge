"""Given (src/logs.py): structured logs and a trace. These pass from the start."""
import json

import pytest

from src import assistant, clock, logs
from tests.helpers import GOLD


def test_log1_cost_mini():
    assert logs.cost_usd(93, 34, "gpt-4.1-mini") == pytest.approx(0.000092)


def test_log1_cost_nano_and_unknown():
    assert logs.cost_usd(1_000_000, 0, "gpt-4.1-nano") == pytest.approx(0.1)
    with pytest.raises(ValueError):
        logs.cost_usd(10, 10, "gpt-x")


def test_log2_record_keys_and_order():
    r = logs.make_record(status="ok", store=1)
    assert list(r) == logs.FIELDS
    assert r["store"] == 1 and r["level"] == "INFO" and r["error"] is None


def test_log2_record_error_level_and_typo():
    assert logs.make_record(status="error")["level"] == "ERROR"
    with pytest.raises(KeyError):
        logs.make_record(status="ok", latency=5)


def test_log3_appends_lines(tmp_path):
    p = tmp_path / "new" / "x.jsonl"
    logs.write_jsonl(p, {"a": 1})
    logs.write_jsonl(p, {"a": 2})
    lines = p.read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["a"] for x in lines] == [1, 2]


def test_log4_timed_records_span():
    clock.reset()
    spans = []

    def slow(x):
        clock.advance(40)
        return x * 2
    assert logs.timed(spans, "double", slow, 21) == 42
    assert spans == [{"step": "double", "ms": 40}]


def test_log4_timed_keeps_span_on_error():
    clock.reset()
    spans = []

    def boom():
        clock.advance(7)
        raise TimeoutError("late")
    with pytest.raises(TimeoutError):
        logs.timed(spans, "generate", boom)
    assert spans == [{"step": "generate", "ms": 7}]


def test_log5_ok_record(tmp_path, monkeypatch):
    clock.reset()
    monkeypatch.setattr(assistant, "load_config",
                        lambda: {"model": "gpt-4.1-mini", "prompt_version": "v1", "timeout_ms": 4000})
    p = tmp_path / "g.jsonl"
    r = logs.ask_logged(GOLD, p, ts="2026-12-31T10:00:00")
    assert [s["step"] for s in r["spans"]] == ["retrieve", "generate", "check"]
    assert r["latency_ms"] == sum(s["ms"] for s in r["spans"])
    assert r["status"] == "ok" and r["numbers_ok"] is True and r["level"] == "INFO"
    assert (r["tokens_in"], r["tokens_out"]) == (90, 32)
    assert r["cost_usd"] == pytest.approx(0.000087)
    assert json.loads(p.read_text(encoding="utf-8").splitlines()[0]) == r


def test_log5_timeout_is_logged(tmp_path, monkeypatch):
    clock.reset()
    monkeypatch.setattr(assistant, "load_config",
                        lambda: {"model": "gpt-4.1-mini", "prompt_version": "v1", "timeout_ms": 500})
    p = tmp_path / "g.jsonl"
    r = logs.ask_logged(GOLD, p, ts="2026-12-31T10:00:00")
    assert r["status"] == "error" and r["error"] == "TimeoutError" and r["level"] == "ERROR"
    assert r["numbers_ok"] is False
    assert [s["step"] for s in r["spans"]] == ["retrieve", "generate"]
    assert r["latency_ms"] == sum(s["ms"] for s in r["spans"]) and r["spans"][1]["ms"] == 500
    assert len(p.read_text(encoding="utf-8").splitlines()) == 1
