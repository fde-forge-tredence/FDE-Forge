# Day 10 starter repo: the store API

This is the finished Day 9 repo plus the Day 10 files. Do the blocks in the order on the Day 10 page.

## Set up (once, before 9:30)

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (Mac/Linux)
python -m pip install -r requirements.txt
python -m pytest -q
```

Expected last line at the start: `59 failed, 142 passed`.
- The 142 Day 9 tests pass. Day 10 adds 59 tests.
- At the end of the day: `201 passed`.

No new installs if Day 9 worked: chainlit already brought fastapi, uvicorn and httpx. No model key needed.

Copy `.env.example` to `.env`, then make up one key and put it on both lines:
```
STORE_API_KEYS=pick-any-long-text
STORE_API_KEY=pick-any-long-text
```

## The stages of every call today

```
R1 Route -> R2 Key -> R3 Limit -> R4 Check input -> R5 Work -> R6 Reply
```

## What is where (Day 10 files)

| Path | What it is | Used in |
|---|---|---|
| app/api.py | The API (FastAPI). Empty blocks A2, A3, B3 for the endpoints | Challenges A, B, 1, 2, 3 |
| app/api_logic.py | What each endpoint computes: empty A1, B2 | Challenges A, B |
| app/api_schemas.py | Request and reply shapes (Pydantic): empty AskIn, AskOut | Challenges B, 2 |
| app/api_security.py | API keys (K1) and the rate limiter (R1, R2) | Challenges 1, 3 |
| app/slow_demo.py, scripts/time_calls.py | The async demo: one broken endpoint | Challenge C |
| app/api_client.py | How the chat window calls the API: empty U1, U2, U3 | Capstone |
| app/chat.py | The Day 9 chat window. U4 makes it use the API | Capstone |
| scripts/call_api.py | Call the running API from the terminal | All day |
| docs/api_contract.md | The API contract to fill in | Checkpoint |
| tests/test_api*.py, test_slow_demo.py | The client's acceptance tests. Do not change. | All day |

## Run the API

```
python -m uvicorn app.api:app --reload        -> http://127.0.0.1:8000/docs
python -m scripts.call_api /health             (in a second terminal)
python -m chainlit run app/chat.py --port 8001 (capstone, in a third terminal)
```

Stop a server with Ctrl+C in its terminal. Before every commit, run `git status`: `.env` must never appear in the list.
