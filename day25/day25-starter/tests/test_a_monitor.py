"""Challenge A: dashboard numbers and alerts."""
import pandas as pd
import pytest

from src import monitor
from tests.helpers import rec, write


def test_a1_load_skips_blank_and_health(tmp_path):
    p = write(tmp_path / "l.jsonl", [rec(ts="2026-12-31T10:05:00", request_id="b"), rec(request_id="a")],
              extra_lines=["", '{"ts": "2026-12-31T09:00:00", "event": "health", "status": "ok"}'])
    df = monitor.load_logs(p)
    assert list(df["request_id"]) == ["a", "b"]
    assert list(df.index) == [0, 1]
    assert pd.api.types.is_datetime64_any_dtype(df["ts"])
    assert df["store"].dtype.kind == "i"


def test_a2_summary_numbers():
    df = pd.DataFrame([rec(latency_ms=v, cost_usd=0.001) for v in range(100, 2100, 100)]
                      + [rec(status="error", numbers_ok=False, latency_ms=4000, cost_usd=0.0),
                         rec(numbers_ok=False, cost_usd=0.001)])
    s = monitor.summary(df)
    assert list(s) == ["requests", "errors", "error_rate_pct", "p95_ms", "cost_total_usd",
                       "cost_per_question_usd", "wrong_numbers"]
    assert s["requests"] == 22 and s["errors"] == 1 and s["error_rate_pct"] == 4.5
    assert s["p95_ms"] == 1995
    assert s["cost_total_usd"] == pytest.approx(0.021) and s["cost_per_question_usd"] == pytest.approx(0.000955)
    assert s["wrong_numbers"] == 1


def test_a3_by_group():
    df = pd.DataFrame([rec(prompt_version="v2", cost_usd=0.003), rec(prompt_version="v1"), rec(prompt_version="v1")])
    t = monitor.by_group(df, "prompt_version")
    assert list(t.columns) == ["prompt_version", "requests", "error_rate_pct", "p95_ms",
                               "cost_per_question_usd", "wrong_numbers"]
    assert list(t["prompt_version"]) == ["v1", "v2"] and list(t["requests"]) == [2, 1]
    assert t.loc[1, "cost_per_question_usd"] == pytest.approx(0.003)


def test_a4_alerts_order_format_and_equal():
    limits = {"error_rate_pct": 5.0, "p95_ms": 2000, "cost_per_question_usd": 0.001, "wrong_numbers": 0}
    s = {"error_rate_pct": 5.0, "p95_ms": 2367, "cost_per_question_usd": 0.00305, "wrong_numbers": 3}
    assert monitor.check_alerts(s, limits) == ["ALERT p95_ms: 2367 > 2000",
                                               "ALERT cost_per_question_usd: 0.00305 > 0.001",
                                               "ALERT wrong_numbers: 3 > 0"]


def test_a4_missing_limit_is_skipped():
    s = {"error_rate_pct": 50.0, "p95_ms": 1, "cost_per_question_usd": 0.0, "wrong_numbers": 9}
    assert monitor.check_alerts(s, {"error_rate_pct": 5.0}) == ["ALERT error_rate_pct: 50.0 > 5.0"]
