import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def ticket(sales: int, customers: int) -> float:
    """Sales per customer, rounded to 2 decimals."""
    if customers <= 0:
        raise ValueError("customers must be more than 0")
    return round(sales / customers, 2)


def read_sales(path: Path) -> int:
    """Add up the numbers in a file, one per line. Log a warning for bad lines."""
    total = 0
    for line in path.read_text().splitlines():
        if line.isdigit():
            total += int(line)
        else:
            logger.warning("skipped bad line: %s", line)
    return total
