import logging
from datetime import date
from pathlib import Path

import pytest

from store_days import (
    DataQualityError,
    LoadResult,
    StoreDay,
    avg_ticket,
    load_store_days,
)


@pytest.fixture
def good_row() -> dict[str, str]:
    return {
        "Store": "1",
        "Date": "2015-07-27",
        "Sales": "6000",
        "Customers": "600",
        "Open": "1",
        "Promo": "1",
    }


def test_from_row_builds_a_store_day(good_row):
    # Arrange is the fixture. Act:
    record = StoreDay.from_row(good_row)
    # Assert:
    assert record == StoreDay(1, date(2015, 7, 27), 6000, 600, True, True)


@pytest.mark.parametrize(
    "column, value, reason",
    [
        ("Sales", "abc", "bad value"),
        ("Customers", "", "bad value"),
        ("Open", "yes", "bad value"),
        ("Date", "27/07/2015", "bad value"),
        ("Sales", "-5", "negative"),
    ],
)
def test_from_row_rejects_bad_values(good_row, column, value, reason):
    good_row[column] = value
    with pytest.raises(DataQualityError, match=reason):
        StoreDay.from_row(good_row)


def test_from_row_rejects_closed_store_with_sales(good_row):
    good_row.update(Open="0", Sales="150")
    with pytest.raises(DataQualityError, match="closed store has sales"):
        StoreDay.from_row(good_row)


def test_from_row_names_missing_column(good_row):
    del good_row["Promo"]
    with pytest.raises(DataQualityError, match="Promo"):
        StoreDay.from_row(good_row)


def test_counts_for_ticket_property():
    assert StoreDay(1, date(2015, 7, 27), 100, 10, True, False).counts_for_ticket
    assert not StoreDay(1, date(2015, 7, 27), 100, 0, True, False).counts_for_ticket
    assert not StoreDay(1, date(2015, 7, 26), 0, 0, False, False).counts_for_ticket


def test_reject_pct_handles_empty_result():
    assert LoadResult().reject_pct == 0.0


def test_load_keeps_good_rows_and_logs_rejects(tmp_path: Path, caplog):
    csv_file = tmp_path / "train.csv"
    csv_file.write_text(
        "Store,Date,Sales,Customers,Open,Promo\n"
        "1,2015-07-27,6000,600,1,1\n"
        "1,2015-07-28,abc,500,1,0\n"
    )
    with caplog.at_level(logging.WARNING):
        result = load_store_days(csv_file)
    assert len(result.good) == 1
    assert [line for line, _ in result.rejects] == [3]
    assert result.reject_pct == 50.0
    assert "line 3 rejected" in caplog.text


def test_load_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_store_days(tmp_path / "nope.csv")


def test_avg_ticket_skips_closed_and_zero_customer_days():
    days = [
        StoreDay(1, date(2015, 7, 27), 6000, 600, True, True),
        StoreDay(1, date(2015, 7, 28), 4000, 500, True, False),
        StoreDay(1, date(2015, 7, 26), 0, 0, False, False),
        StoreDay(3, date(2015, 7, 27), 3000, 0, True, True),
        StoreDay(3, date(2015, 7, 28), 2000, 250, True, False),
    ]
    assert avg_ticket(days) == {1: 9.09, 3: 8.0}


def test_sample_file_end_to_end():
    result = load_store_days(Path("data/sample_train.csv"))
    assert len(result.good) == 8
    assert [line for line, _ in result.rejects] == [7, 10, 11, 13]
    assert avg_ticket(result.good) == {1: 9.09, 2: 10.0, 3: 8.0, 4: 10.0}
