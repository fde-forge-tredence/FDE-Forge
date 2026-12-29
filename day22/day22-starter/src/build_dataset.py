"""Run Challenge A end to end: python -m src.build_dataset"""
import json

from src.dataset import clean_notes, load_notes, load_sales, split_by_store, to_example, write_jsonl

SALES = "data/raw/train_eda.csv"
NOTES = "data/notes/analyst_notes_raw.jsonl"


def main() -> None:
    sales = load_sales(SALES)
    notes = load_notes(NOTES)
    print(f"Raw notes: {len(notes)}")
    kept, dropped = clean_notes(notes, sales)
    print("Dropped: " + ", ".join(f"{k} {v}" for k, v in dropped.most_common()))
    print(f"Kept: {len(kept)}")
    split = json.load(open("config/split.json"))
    parts = split_by_store([to_example(k) for k in kept], split["val_stores"], split["test_stores"])
    stores = {name: {ex["store"] for ex in rows} for name, rows in parts.items()}
    print("Split by store: " + ", ".join(
        f"{name} {len(rows)} ({len(stores[name])} stores)" for name, rows in parts.items()))
    overlap = (stores["train"] & stores["val"]) | (stores["train"] & stores["test"]) | (stores["val"] & stores["test"])
    print(f"Stores in more than one part: {len(overlap)}")
    for name, rows in parts.items():
        write_jsonl(rows, f"data/curated/{name}.jsonl")
    print("Wrote data/curated/train.jsonl, val.jsonl, test.jsonl")


if __name__ == "__main__":
    main()
