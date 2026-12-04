# Day 6 starter repo: prompts for Copilot and for grounded answers

Everyone in the batch starts from this repo. Do the labs in the order on the Day 6 page.

## Set up (once, before 9:30)

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (Mac/Linux)
python -m pip install -r requirements.txt
python -m pytest -q
```

Expected last line at the start: `20 failed, 20 passed`. Nothing is built yet.
- 9 failures in tests/test_validate.py: Guided lab A fixes them.
- 7 failures in tests/test_answer_lab.py: Guided lab C fixes them.
- 4 failures in tests/test_library.py: Challenge 1 fixes them.
At the end of the day: `40 passed`.

## The stages of every prompt you write today

```
P1 Write the prompt -> P2 Get the output -> P3 Check the shape -> P4 Check the facts -> P5 Keep or reject -> P6 Log it
```

## What is where

| Path | What it is | Used in |
|---|---|---|
| data/train_sample.csv | 30 daily sales rows, real Rossmann columns, 6 bad rows planted | Lab A |
| data/store_sample.csv | 6 stores, real Rossmann columns | Lab A, Challenge 3 |
| examples/weak_clean_output.py | What Copilot gave for "clean the data" | Lab A hunt |
| prompts/weak_clean.md | The weak prompt | Lab A |
| prompts/validate_sales_prompt.md | Six-part prompt to fill in | Lab A |
| src/validate.py | Empty validate_sales(). Copilot writes it | Lab A |
| src/report.py | weekly_sales_by_store() to refactor; promo_uplift() is UAT-locked | Lab B |
| src/features.py | Promo2 and competition helpers | Challenge 3 |
| data/docs/ | The 4 Day 5 store documents (UAT-locked) | Lab C, Challenge 2, capstone |
| eval/test_set.json | 33 questions, each with the top 3 paragraphs Day 5 search found | Lab C, Challenge 2 |
| app/answer_lab.py | 3 empty functions. Copilot writes them | Lab C |
| app/schemas.py | The output contract (Pydantic GroundedAnswer) | Lab C |
| app/answer.py | Asks one test question with one template | Lab C |
| app/score.py, app/run_ab.py | Score answers H1-H4, run an A/B test | Challenge 2 |
| app/retrieve.py | Day 5 search in one file (toy embedder) | Capstone |
| app/ask.py | Ask any question end to end | Capstone |
| prompts/demo/ | Zero-shot, few-shot and quote-first templates | Talk 3, Lab C |
| prompts/answer_v1.md | Weak answer prompt (version A) | Challenge 2 |
| prompts/library/ | Prompt template library | Challenge 1 |
| prompt_log.md | Log of every prompt you keep | All day, checkpoint |
| .github/copilot-instructions.md | Rules Copilot reads, incl. files it must never modify | All day |

## Model access

No key: `--provider replay` reads saved replies in eval/replay/. It only knows the prompts saved there.
With a key: set ANTHROPIC_API_KEY and use `--provider anthropic`, or set GEMINI_API_KEY and use `--provider gemini`.

## Commit after each lab

```
git add -A
git commit -m "Lab A: validate_sales from six-part prompt"
```
