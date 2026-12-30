# Day 22: Fine-tuning a model to write like the client's analysts

The client wants the assistant to write weekly store notes like their analysts do.
Today you build the training set, run LoRA and change its settings, read a real fine-tuning log,
and decide with numbers whether fine-tuning is worth it.

## Set up
```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```
Only pandas, numpy and pytest. No API key. No GPU.

## Folders
| Folder | What is in it |
|---|---|
| `data/raw/train_eda.csv` | Daily sales for 62 stores, 1 Jan 2013 to 31 Jul 2015 |
| `data/notes/analyst_notes_raw.jsonl` | The client's past weekly notes, one per line, not yet checked |
| `data/docs/analyst_style.md` | How the analysts write a note |
| `data/curated/` | Your training files go here |
| `config/split.json` | Which stores are held out for validation and test |
| `config/costs.json` | Prices and effort used for the comparison (made up for class) |
| `runs/sample/` | A sample fine-tuning run prepared for class: the log and three sets of answers |
| `notebooks/day22_qlora_colab.ipynb` | The real QLoRA fine-tune. It needs a GPU, so it runs on Google Colab. |
| `src/` | The code |
| `tests/` | Acceptance tests |
| `docs/fine_tune_decision.md` | The team decision memo |

## Run
```
python -m pytest
python -m src.build_dataset
python -m src.lora_demo
python -m src.read_log runs/sample/qlora_log.csv
python -m src.compare runs/sample
```

## Readiness Arena
At the end of the day, type your name in `lab_day22.py` and run `python lab_day22.py`.
Open `day22_quiz.html` in your browser, answer it and click Download.
Then push both from `genai/dashboard` with `python devpro.py push 22`.
