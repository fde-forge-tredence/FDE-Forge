# FDE Forge Day 2 starter pack

## Setup (once)

```
python -m venv .venv
.venv\Scripts\activate
pip install pytest ruff black pre-commit
git init
```

- `pilot.py`: the scrappy pilot script you rescue in B2. Don't edit it.
- `pilot_explained.py`: the same code, with a comment on every line
- `tests/test_store_days.py`: QA tests that judge your rescued store_days.py. UAT-locked.
- `data/sample_train.csv`: guided-lab sample (12 rows, 4 bad on purpose)
- `pyproject.toml`, `.pre-commit-config.yaml`: black, ruff, pytest settings
- `c1_config.py` ... `c5_pipeline.py`: challenge starters (legacy or empty)
- `tests/test_c*.py`: acceptance tests. UAT-locked: do not edit.
- `copilot/merge_demo.py`: afternoon lab E2
- `challenge/`: Rossmann 4-week sample for the data challenge

In B2 you create ONE new file, `store_days.py`, in this folder. It does the same job as pilot.py, the right way.
Run tests with `python -m pytest -q` from this folder.
