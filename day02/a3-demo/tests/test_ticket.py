import logging

import pytest

from ticket import read_sales, ticket


# 1. A plain test: set up, call, check.
def test_ticket_normal_day():
    assert ticket(2000, 250) == 8.0


# 2. pytest.raises: the test PASSES only if ticket() raises ValueError.
def test_ticket_zero_customers_raises():
    with pytest.raises(ValueError):
        ticket(3000, 0)


# 3. parametrize: one test, run once per row of inputs (3 runs here).
@pytest.mark.parametrize(
    "sales, customers, expected",
    [(6000, 600, 10.0), (1000, 3, 333.33), (0, 10, 0.0)],
)
def test_ticket_many_inputs(sales, customers, expected):
    assert ticket(sales, customers) == expected


# 4. tmp_path: pytest gives this test a new empty folder. We write a fake file there.
# 5. caplog: pytest catches log messages, so the test can check them.
def test_read_sales_skips_bad_line(tmp_path, caplog):
    f = tmp_path / "sales.txt"
    f.write_text("100\nabc\n200\n")
    with caplog.at_level(logging.WARNING):
        total = read_sales(f)
    assert total == 300
    assert "skipped bad line: abc" in caplog.text
