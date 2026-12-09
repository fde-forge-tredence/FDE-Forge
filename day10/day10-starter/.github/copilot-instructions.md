# Copilot instructions for the Day 10 starter repo

- Python 3.11. Use only the standard library, pandas, numpy, pydantic, plotly, streamlit, chainlit,
  fastapi, uvicorn and httpx. Do not add new libraries.
- The data is data/raw/train_eda.csv and data/raw/store_eda.csv, loaded with src.dashboard_data.load_kept(). Real columns only:
  Store, DayOfWeek, Date, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday,
  StoreType, Assortment, CompetitionDistance, CompetitionOpenSinceMonth, CompetitionOpenSinceYear,
  Promo2, Promo2SinceWeek, Promo2SinceYear, PromoInterval. Never invent a column.
- Layers: the screens (app/dashboard.py, app/chat.py) -> the API (app/api.py) -> plain functions
  (app/api_logic.py, src/dashboard_data.py, app/answer.py). Endpoints only check the request and call one plain function.
- Every request and reply has a Pydantic model in app/api_schemas.py. Never rename or remove a field in a reply.
- Every endpoint except /health needs the X-API-Key header. Never put a key in a URL, a log, a print or an error message.
- Never write a finding as a cause. Never write an API key, token or password in code or config.

## Files you may change today
- app/api.py, app/api_logic.py, app/api_schemas.py, app/api_security.py
- app/slow_demo.py (only wait_blocking)
- app/api_client.py, app/chat.py
- docs/api_contract.md

## Never modify
- Anything in tests/ (the client's acceptance tests)
- Anything in data/, eval/ or prompts/
- src/report.py: promo_uplift() is UAT-LOCKED
- src/ (Day 8 and Day 9, finished), app/chat_logic.py, app/feedback.py, app/dashboard.py
- app/answer.py, app/llm.py, app/retrieve.py, app/schemas.py, app/validate_input.py, app/settings.py

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.
