# Copilot instructions for the Day 12 starter repo

- Python 3.11 or newer. Use only the standard library, pandas, numpy, pydantic, plotly, streamlit, chainlit,
  fastapi, uvicorn, httpx, pytest and pytest-cov. Do not add new libraries.
- The data is data/raw/train_eda.csv and data/raw/store_eda.csv, loaded with src.dashboard_data.load_kept(). Real columns only:
  Store, DayOfWeek, Date, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday,
  StoreType, Assortment, CompetitionDistance, CompetitionOpenSinceMonth, CompetitionOpenSinceYear,
  Promo2, Promo2SinceWeek, Promo2SinceYear, PromoInterval. Never invent a column.
- Layers: the screens (app/dashboard.py, app/chat.py) -> the API (app/api.py) -> plain functions
  (app/api_logic.py, src/dashboard_data.py, app/answer.py).
- Never write a finding as a cause. Never write an API key, token or password in code, config, docs or tests.

## Today we join the parts into one flow
- Screens never import the assistant code. They ask questions through the API, with app/api_client.py.
  The dashboard's tiles and charts still read the data directly (Day 9). Do not move them today.
- Every answer that leaves the API has a source, or it is a refusal.
- Never change a client test to make it pass. Never lower min_score in config/flow.json without a written reason.

## Files you may change today
- app/flow.py and app/smoke.py (today's files)
- The /ask, /ask/trace and /health/parts endpoints in app/api.py
- app/dashboard.py, only the B3 blocks
- tests/test_end_to_end.py (new), README.md and everything in docs/
- show_and_tell/, results/insight_pack.md, results/promo_writeup.md
- .github/copilot-instructions.md

## Never modify (UAT-locked: scripts/check_locked.py fails if you do)
- The client's tests: every file in tests/ except tests/test_end_to_end.py, and tests/conftest.py
- src/report.py: promo_uplift() is UAT-LOCKED
- scripts/check_*.py (check_done.py too), scripts/plant_bug.py, scripts/planted_bugs.py, config/locked_files.json
- Anything in data/, eval/ or prompts/

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.

## Day 21: Text-to-SQL
- The analytical database is data/analytics/rossmann.db: tables stores and store_days, view open_days.
  Its real tables and columns are in the schema card (t2s/ground.py) and config/sql_notes.json. Never invent one.
- SQL written by a model runs only through run_safe() in t2s/guard.py. Never open the database for writing in t2s/.
- Values from users go into SQL as parameters (?), never pasted into the SQL text.
- Files you may change today: t2s/model.py, t2s/ground.py, t2s/guard.py, t2s/score.py, prompts/sql_generate.md,
  sql/day21/, sql/focus_stores.sql, results/.
- Never modify: t2s/standin.py, t2s/agent.py, eval/sql_questions.json, eval/sql_replay.json, config/sql_notes.json,
  tests/test_day21_*.py, scripts/*_sql*.py.

## Day 24: CI, Docker and quality gates
- The image is built from Dockerfile (two stages: build, runtime) and installs from requirements.lock, never requirements.txt.
- docker-compose.yml runs two services from one image: api (port 8000) and dashboard (port 8501).
  Inside a container, localhost is that container. Services find each other by service name (http://api:8000).
- Never put a key, token or password in Dockerfile, docker-compose.yml, .github/workflows/ or .dockerignore. Keys come from .env (env_file).
- .github/workflows/ci.yml: the build job must need the test job. Never remove a step to make CI green.
- Never lower a limit in config/gates.json to make the quality gate pass. A changed limit needs a written reason in results/gates.md.
- Never modify: tests/test_day24_kb.py, tests/test_day24_docker.py, tests/test_day24_ci.py, tests/test_day24_challenge.py,
  scripts/check_docker.py, scripts/check_ci.py, scripts/local_ci.py, scripts/quality_gate.py, scripts/kb_check.py,
  gates/kb.py, scripts/night_merge.py, scripts/check_night.py, .github/workflows/tests.yml.
