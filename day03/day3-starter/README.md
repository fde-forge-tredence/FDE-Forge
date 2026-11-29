# FDE Forge Day 3 starter: the store-day table

## Setup (once)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
```

Expected at the start: `1 failed, 18 errors`. Nothing is built yet.
SQLite needs no install. It is part of Python (`import sqlite3`).

## Files

- `src/prep.py`: the only file you edit. Six functions, S1 to S6.
- `tests/test_prep.py`: QA tests. UAT-locked: do not edit.
- `data/raw/train_sample.csv`: 12 stores, 29 Jun to 26 Jul 2015, 337 rows. UAT-locked.
- `data/raw/store_sample.csv`: the same 12 stores. UAT-locked.
- `data/curated/`: `rossmann.db` is written here when you run `python -m src.prep`.
- `.github/copilot-instructions-draft.md`: in lab L1 you fill in its 4 TODO lines, then rename it to `copilot-instructions.md`. Copilot only reads the file once it has that exact name.
- `extras/attention_by_hand.py`: the afternoon attention step (lab G4) in 5 lines of Python.

## Run one step's tests

```
python -m pytest -q -k s1
```

When all six steps are done: `python -m pytest -q` gives `19 passed`.
