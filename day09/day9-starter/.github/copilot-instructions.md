# Copilot instructions for the Day 9 starter repo

- Python 3.11. Use only the standard library, pandas, numpy, pydantic, plotly, streamlit and chainlit. Do not add new libraries.
- The data is data/raw/train_eda.csv and data/raw/store_eda.csv, loaded with src.dashboard_data.load_kept(). Real columns only:
  Store, DayOfWeek, Date, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday,
  StoreType, Assortment, CompetitionDistance, CompetitionOpenSinceMonth, CompetitionOpenSinceYear,
  Promo2, Promo2SinceWeek, Promo2SinceYear, PromoInterval. Never invent a column.
- Numbers for the screens live in plain functions (src/dashboard_data.py, app/chat_logic.py, app/feedback.py).
  The screen files (app/dashboard.py, app/chat.py) only call them and show the result.
- Labels on screen are plain business words with units, e.g. "Sales per day (EUR)". No column names like AvgSales.
- The chat answers only from the store documents, through app.chat_logic.answer_question(). Never answer from general knowledge.
- Never write a finding as a cause. Never write an API key, token or password in code or config.

## Files you may change today
- src/dashboard_data.py, app/dashboard.py
- app/chat_logic.py, app/chat.py
- app/feedback.py

## Never modify
- Anything in tests/ (the client's acceptance tests)
- Anything in data/, eval/ or prompts/
- src/report.py: promo_uplift() is UAT-LOCKED
- src/eda.py, src/promo.py, src/charts.py (Day 8, finished)
- app/answer.py, app/llm.py, app/retrieve.py, app/schemas.py, app/validate_input.py

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.
