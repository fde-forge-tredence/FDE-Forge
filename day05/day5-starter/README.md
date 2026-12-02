# FDE Forge Day 5 starter: semantic search over Rossmann store documents

## Setup (once, before 9:30)

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Expected last line at the start: `19 failed, 3 errors`. Nothing is built yet.
The install takes 3 to 8 minutes. `sentence-transformers` brings PyTorch (about 200 MB).

## The stages you build

```
S1 Load -> S2 Count tokens -> S3 Chunk -> S4 Embed -> S5 Index -> S6 Search -> S7 Measure
```

## Files

- `src/search_lab.py`: the only Python file you edit. 8 functions: S1 and S3 to S7, plus C1. S2 (count tokens) is given.
- `config/search_config.json`: the search settings. You change it in the capstone.
- `results/writeup.md`: your 5-line tuning write-up. You fill it in the challenge.
- `src/embedders.py`: two embedders. UAT-locked: do not edit.
  - `toy`: counts words. No download. The tests use it.
  - `minilm`: the real model all-MiniLM-L6-v2. First use downloads about 90 MB.
- `src/tokens.py`, `src/explore.py`, `src/search.py`, `src/tune.py`, `src/pipeline.py`: given programs. Do not edit.
- `tests/test_search_lab.py`: QA tests. UAT-locked: do not edit.
- `data/docs/`: 4 short Rossmann-style documents written for this course. They are not real Rossmann policies.
- `data/eval/questions.json`: the 25 test questions. UAT-locked.

## Run one stage's tests

```
python -m pytest -q -k s1
```

## The programs

```
python -m src.tokens --bpe          # Talk 1: watch BPE merges
python -m src.tokens                # Lab B step B0: tokens per document
python -m src.explore --embedder toy
python -m src.explore --embedder minilm
python -m src.search "Who approves Sunday opening?"
python -m src.tune --embedder minilm
```

When everything is done: `python -m pytest -q` gives `19 passed`.
If the MiniLM download fails on your laptop, add `--embedder toy` to any command.
