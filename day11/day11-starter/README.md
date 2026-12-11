# Rossmann Store Insight Copilot

> DRAFT written by Copilot. Not checked against the code yet.
> Prompt used: "Write a README for this repo: what it does, how to run it, the API, the data."

## What it does
- Shows store managers their key numbers on a dashboard (`app/dashboard.py`).
- Answers questions about store rules from the store documents in `data/docs/`, with sources (`app/chat.py`).
- Gives other apps the same numbers and answers through a web API (`app/api.py`).

## The data
- The data is loaded from `data/curated/rossmann.db`.
- It covers 62 stores and 48,115 open store-days, from 1 Jan 2013 to 31 Jul 2015.
- Closed days and days with 0 sales are left out of every number.
- Run `python -m scripts.seed_data` to rebuild the data from the Kaggle files.

## Set up
```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```
Copy `.env.example` to `.env` and fill in your keys.

## Run it
- The API: `python -m uvicorn app.api:app --reload`, then open http://127.0.0.1:8000/docs
- The chat window: `python -m chainlit run app/chat.py --port 8001`
- The dashboard: `python -m streamlit run app/dashboard.py`

## The API
- Every endpoint, including `/health`, needs the `X-API-Key` header.
- API keys are kept in `config/app_config.json`.
- Each key may make 100 calls per minute. Call 101 gets status 429.
- `GET /store/{id}/kpis` returns the total sales for the dates asked, plus customers and store-days.
- `GET /store/{id}/days` returns every day in the dates asked, including closed days (sales 0).
- `GET /store/{id}/days` accepts at most 31 days per call.
- `POST /ask` answers a question from the store documents and lists its sources.
- A store that is not in the data gets status 404.

## Tests
- Run the unit tests with `python -m pytest tests/unit`.
- The client's acceptance tests are in `tests/`. Do not change them.
- `src/report.py` holds `promo_uplift()`, which is UAT-locked.
