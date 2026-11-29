# Day 4 starter: model benchmark, memo, matrix, pitch

What you end with today:

1. `results/` holds 3 CSV files from the benchmark notebook.
2. `memo/model_memo.md` recommends one model for the Rossmann copilot.
3. `memo/value_effort_matrix.md` places 6 retail AI ideas and names one "do not use AI" case.
4. `pitch/pitch_3min.md` is your team's 3-minute defence outline.
5. `python -m pytest` shows `4 passed`. Then you commit.

| Folder | What goes in it | When |
|---|---|---|
| `notebooks/` | `day4-benchmark-lab.ipynb` (open it in Colab) | Guided lab, 2:05 |
| `results/` | `benchmark_raw.csv`, `benchmark_scored.csv`, `summary.csv` (downloaded from Colab) | End of guided lab |
| `memo/` | the memo and the matrix | Challenge, 3:30 |
| `pitch/` | the pitch outline | 4:30 |
| `tests/` | checks that every file is there and filled in. Do not edit. | Checkpoint, 5:30 |

Run the checks:

```
python -m pip install -r requirements.txt
python -m pytest
```

Before you commit: `git diff --stat` must show only files in `results/`, `memo/`, `pitch/` and `notebooks/`. No API key anywhere.
