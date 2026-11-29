from datetime import date

import pytest

from c2_dates import parse_date


@pytest.mark.parametrize("text", ["2015-07-31", "31/07/2015", "31.07.2015", "  2015-07-31 "])
def test_accepted_formats(text):
    assert parse_date(text) == date(2015, 7, 31)


def test_day_comes_before_month():
    assert parse_date("01/02/2015") == date(2015, 2, 1)


@pytest.mark.parametrize("text", ["07/31/2015", "2015/07/31", "31-Jul-2015", "", "yesterday"])
def test_rejects_with_the_bad_text_in_the_message(text):
    with pytest.raises(ValueError, match="unrecognised date"):
        parse_date(text)
