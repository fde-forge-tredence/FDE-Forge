# c2_dates.py  (legacy: only handles one format, crashes with an unhelpful error)
from datetime import datetime

def parse_date(text):
    return datetime.strptime(text, "%Y-%m-%d").date()
