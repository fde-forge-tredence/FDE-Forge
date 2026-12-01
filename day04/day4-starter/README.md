# Day 4 starter: model benchmark, model picker, memo, matrix, pitch

Everything you run is in VS Code on your laptop. No Colab, no GPU, no API key. It needs only Python, pandas and pytest.

What you end with today:

1. `memo/archetype_picks.md` names the kind of model for 4 Rossmann jobs (Challenge A). No test: the class discusses it in Show & tell.
2. `results/` holds 3 CSV files from the benchmark (Challenge B): `python -m src.benchmark`.
3. `src/pick_model.py` picks a model under the client's rules (Guided lab 3, with Copilot).
4. `memo/model_memo.md` recommends one model for the Rossmann copilot (Challenge 1).
5. `memo/value_effort_matrix.md` places 6 retail AI ideas and names one "do not use AI" case (Challenge 2).
6. `pitch/pitch_3min.md` is your team's 3-minute defence outline (client simulation).
7. `python -m pytest` shows `9 passed`. You commit at the end of each lab.

| Folder | What is in it | When |
|---|---|---|
| `memo/archetype_picks.md` | Challenge A table | 9:50 |
| `src/benchmark.py`, `data/`, `prompts/`, `config/` | the benchmark (do not edit) | Challenge B, 11:15 |
| `results/` | the CSV files the benchmark writes | Challenge B |
| `notebooks/` | the Colab notebook the trainer runs live | Guided lab 2, 1:30 (trainer walkthrough) |
| `src/pick_model.py` | the model picker you build | Guided lab 3, 2:15 |
| `memo/` | the memo and the matrix | Challenges 1 and 2, 3:15 |
| `pitch/` | the pitch outline | 4:15 |
| `tests/` | checks. Do not edit. | End of each lab |

Run the checks:

```
python -m pip install -r requirements.txt
python -m pytest
```

At the start you see `9 failed`. Each lab turns some of them green.

Before you commit: `git diff --stat` must show only files in `memo/`, `results/`, `src/` and `pitch/`.
