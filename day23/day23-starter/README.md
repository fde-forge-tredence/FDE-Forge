# Day 23 starter: 7-day store sales forecast

The client asks: "How much will each store sell next week?"
You build a baseline, features, an XGBoost model, a driver analysis and a model card.

## Set up
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python -m pytest

At the start every test fails. No API key is needed today.

## Folders
| Path | What it holds |
|---|---|
| data/raw/train.csv | 62 stores, every day, 1 Jan 2013 to 31 Jul 2015 |
| data/raw/store.csv | One row per store: type, assortment, competition, Promo2 |
| data/raw/next_week.csv | The client's plan for 1 to 7 Aug 2015: open days and promo days. No sales. |
| src/ | Your code. data.py and pipeline.py are given. |
| scripts/ | End-to-end runs. Run them with python -m scripts.NAME |
| tests/ | The acceptance tests |
| docs/model_card.md | Your model card (checkpoint) |
| results/ | Files the scripts write |
| lab_day23.py | Saves your result for the Readiness Arena |

## End-to-end runs
    python -m scripts.run_baseline
    python -m scripts.run_model
    python -m scripts.forecast_week
    python -m scripts.ask_forecast        # add --no-llm if there is no VM key
    python -m scripts.challenge_run
    python -m scripts.forecast_week challenge

## The LLM step (gpt-4.1-mini on your VM)
scripts/ask_forecast.py calls gpt-4.1-mini through src/llm.py. It reads the key from
environment variables only: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY
(optional AZURE_OPENAI_DEPLOYMENT, default gpt-4.1-mini). Never write the key in a file or commit it.
No key: python -m scripts.ask_forecast --no-llm prints a plain answer from the same numbers.
