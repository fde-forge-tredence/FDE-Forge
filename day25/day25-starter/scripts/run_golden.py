"""Given. Ask the 20 golden questions and log each one.

Run:  python -m scripts.run_golden                  stand-in model, writes logs/golden.jsonl
      python -m scripts.run_golden --live           gpt-4.1-mini on Azure, writes logs/live.jsonl
      python -m scripts.run_golden --live --prompt v2   the same with prompt v2 (added to logs/live.jsonl)
The model, prompt and timeout come from config/app.json (--prompt overrides the prompt).
The stand-in log is started fresh each run, so its numbers are the same on every laptop.
The live log keeps adding lines, so you can compare v1 and v2 on the monitor page.
With --live but no Azure key on this machine, it says so and uses the stand-in.
"""
import argparse
import csv
from pathlib import Path

from src import assistant, clock, llm, logs


def run(log_path, fresh: bool = True) -> list[dict]:
    log_path = Path(log_path)
    if fresh and log_path.exists():
        log_path.unlink()
    clock.reset()
    with open(assistant.ROOT / "data" / "golden.csv", encoding="utf-8") as fh:
        return [logs.ask_logged(q, log_path) for q in csv.DictReader(fh)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("log", nargs="?")
    ap.add_argument("--live", action="store_true", help="call gpt-4.1-mini on Azure")
    ap.add_argument("--prompt", choices=["v1", "v2"])
    a = ap.parse_args()
    cfg = assistant.load_config()
    if a.prompt:
        cfg["prompt_version"] = a.prompt
        assistant.load_config = lambda: dict(cfg)
    live = a.live and llm.has_key()
    if a.live and not live:
        print("No Azure key on this machine (AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY): using the stand-in model.")
    assistant.LIVE = live
    path = a.log or ("logs/live.jsonl" if a.live else "logs/golden.jsonl")
    records = run(path, fresh=not a.live)
    ok = sum(r["status"] == "ok" for r in records)
    right = sum(bool(r["numbers_ok"]) for r in records)
    who = f"{cfg['model']} (live)" if live else f"{cfg['model']} (stand-in)"
    print(f"Asked {len(records)} questions with prompt {cfg['prompt_version']} on {who}. {ok} ok, {right} right numbers.")
    print(f"Wrote {path}")
    first = records[0]
    print("First line:", {k: first[k] for k in ["question_id", "tokens_in", "tokens_out", "latency_ms", "status"]},
          f"cost_usd {first['cost_usd']:.6f}")
