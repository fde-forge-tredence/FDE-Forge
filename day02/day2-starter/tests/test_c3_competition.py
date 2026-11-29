from datetime import date

import pytest

from c3_competition import competition_open_months

ON = date(2015, 7, 31)


@pytest.mark.parametrize(
    "month, year, expected",
    [
        ("9", "2008", 82),  # store 1 in the real store.csv
        ("7", "2015", 0),  # opened this month
        ("9.0", "2008", 82),  # pandas writes floats when a column has blanks
        ("12", "2014", 7),
    ],
)
def test_months_open(month, year, expected):
    assert competition_open_months(ON, month, year) == expected


def test_blank_means_unknown_not_zero():
    assert competition_open_months(ON, "", "") is None
    assert competition_open_months(ON, " ", "2010") is None


def test_competitor_not_open_yet_is_zero():
    assert competition_open_months(ON, "3", "2016") == 0


@pytest.mark.parametrize(
    "month, year, word",
    [
        ("13", "2010", "1-12"),
        ("Sept", "2010", "not a number"),
        ("9", "twenty", "not a number"),
        ("9.5", "2010", "whole number"),
    ],
)
def test_nonsense_is_rejected_with_a_clear_message(month, year, word):
    with pytest.raises(ValueError, match=word):
        competition_open_months(ON, month, year)
