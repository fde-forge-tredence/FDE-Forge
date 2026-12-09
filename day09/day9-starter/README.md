# Day 9 starter repo: dashboard and chat for the store manager

This is the finished Day 8 repo plus the Day 9 files. Do the blocks in the order on the Day 9 page.

## Set up (once, before 9:30)

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (Mac/Linux)
python -m pip install -r requirements.txt
python -m pytest -q
```

Expected last line at the start: `27 failed, 115 passed`.
- The 115 Day 8 tests pass. Day 9 adds 27 tests.
- At the end of the day: `142 passed`.

Two new libraries today: streamlit (dashboard) and chainlit (chat window). No API key needed.

## The stages today

```
D1 Data -> D2 KPIs -> D3 Charts -> D4 Page -> D5 Chat -> D6 Feedback
```

## What is where (Day 9 files)

| Path | What it is | Used in |
|---|---|---|
| src/dashboard_data.py | The numbers for the dashboard: 5 empty functions A1, A2, B1, B2, B3 | Challenges A and B |
| app/dashboard.py | The dashboard page (Streamlit), with placeholders P1 to P6 and F4 | Challenges A and B, Challenge 1 |
| app/chat_logic.py | What the chat does with one question: 3 empty functions C1, C2, C3 | Challenge C |
| app/chat.py | The chat window (Chainlit), with placeholders P7 to P9, F4 and F5 | Challenge C, Challenge 1 |
| app/feedback.py | The feedback log: 3 empty functions F1, F2, F3 | Challenge 1 |
| chainlit.md | The text behind the "Readme" link in the chat window | Challenge C |
| tests/test_dashboard_data.py, test_dashboard_page.py, test_chat_logic.py, test_feedback.py | The client's acceptance tests. Do not change. | All day |

## Run the two apps

```
python -m streamlit run app/dashboard.py      -> opens http://localhost:8501
python -m chainlit run app/chat.py            -> open http://localhost:8000
```

Stop an app with Ctrl+C in its terminal. Run each app in its own terminal.

## Model access

No key: the chat uses saved replies (replay). It knows only the 33 questions in eval/test_set.json.
With a key in .env: set CHAT_PROVIDER=anthropic or CHAT_PROVIDER=gemini before running the chat.
