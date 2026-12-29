"""Acceptance tests for Challenge C (reading the training log)."""
import pandas as pd
import pytest

from src.trainlog import best_epoch, load_log, overfit_epoch


def test_load_sample_log():
    df = load_log("runs/sample/qlora_log.csv")
    assert list(df["epoch"]) == [1, 2, 3, 4]


def test_load_log_missing_column(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("epoch,train_loss\n1,0.5\n")
    with pytest.raises(ValueError):
        load_log(p)


def test_no_overfit():
    df = pd.DataFrame({"epoch": [1, 2], "train_loss": [1.0, 0.5], "val_loss": [1.1, 0.6]})
    assert overfit_epoch(df) is None and best_epoch(df) == 2
