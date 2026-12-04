# Copilot instructions for the Day 6 starter repo

- Python 3.11. Use pandas and pydantic only. Do not add new libraries.
- Keep the column names exactly as in data/train_sample.csv line 1 and data/store_sample.csv line 1.
- Dates in train_sample.csv are text in the format YYYY-MM-DD. Never guess another format.
- Never drop or change a data row silently. Bad rows go to a rejects table with a reason.

## Never modify
- Anything in tests/  (the client's acceptance tests)
- Anything in data/ or eval/
- Anything in app/ except app/answer_lab.py
- src/report.py function promo_uplift (lines 31-38). It is UAT-locked.

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.
