import csv
import logging

import pytest

from c5_pipeline import PipelineError, PipelineResult, main, run_pipeline

HEADER = "Store,Date,Sales,Customers,Open,Promo\n"
GOOD = "1,2015-07-27,6000,600,1,1\n"
BAD = "1,2015-07-28,abc,500,1,0\n"


def write(tmp_path, body):
    path = tmp_path / "train.csv"
    path.write_text(HEADER + body)
    return path


def test_clean_file_passes_through(tmp_path):
    src = write(tmp_path, GOOD * 20)
    out, rej = tmp_path / "out.csv", tmp_path / "rej.csv"
    assert run_pipeline(src, out, rej) == PipelineResult(20, 20, 0)
    assert out.read_text().splitlines()[0] == HEADER.strip()
    assert len(out.read_text().splitlines()) == 21


def test_rejects_file_has_line_and_reason(tmp_path):
    src = write(tmp_path, GOOD * 19 + BAD)
    out, rej = tmp_path / "out.csv", tmp_path / "rej.csv"
    result = run_pipeline(src, out, rej)
    assert result == PipelineResult(20, 19, 1)
    rows = list(csv.DictReader(rej.open()))
    assert rows[0]["line"] == "21"
    assert "bad value" in rows[0]["reason"]


def test_too_many_rejects_stops_but_still_writes_rejects(tmp_path, caplog):
    src = write(tmp_path, GOOD * 8 + BAD * 2)
    out, rej = tmp_path / "out.csv", tmp_path / "rej.csv"
    with caplog.at_level(logging.INFO), pytest.raises(PipelineError, match="20.0%"):
        run_pipeline(src, out, rej)
    assert rej.exists() and len(rej.read_text().splitlines()) == 3
    assert "2 rejected" in caplog.text


def test_empty_file_is_an_error(tmp_path):
    with pytest.raises(PipelineError, match="no data rows"):
        run_pipeline(write(tmp_path, ""), tmp_path / "o.csv", tmp_path / "r.csv")


def test_main_exit_codes(tmp_path):
    out, rej = str(tmp_path / "o.csv"), str(tmp_path / "r.csv")
    assert main([str(write(tmp_path, GOOD * 20)), out, rej]) == 0
    assert main([str(write(tmp_path, GOOD + BAD)), out, rej]) == 1
    assert main([str(write(tmp_path, GOOD + BAD)), out, rej, "--max-reject-pct", "60"]) == 0
    assert main([str(tmp_path / "missing.csv"), out, rej]) == 2
