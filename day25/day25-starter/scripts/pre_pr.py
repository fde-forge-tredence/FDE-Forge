"""Given. The pre-PR check: lint -> test -> evaluate -> scan -> document. Stops at the first red stage.

Run:  python -m scripts.pre_pr              (all stages)
      python -m scripts.pre_pr --only test  (one stage: this is what GitHub Actions calls)
Exit code 0 = all green, 1 = something is red.
"""
import json
import sys

from src import assistant, prepr

if __name__ == "__main__":
    stages = json.loads((assistant.ROOT / "config" / "prepr.json").read_text(encoding="utf-8"))["stages"]
    if "--only" in sys.argv:
        name = sys.argv[sys.argv.index("--only") + 1]
        stages = [s for s in stages if s["name"] == name]
        if not stages:
            sys.exit(f"No stage called {name}")
    results = prepr.run_chain(stages)
    marks = {True: "PASS", False: "FAIL", None: "skip"}
    for r in results:
        print(f"{marks[r['ok']]:4s}  {r['stage']:9s} {r['seconds']:5.1f}s  {r['last_line'] or 'clean'}")
    green = all(r["ok"] for r in results)
    print("\nREADY FOR PR" if green else "\nNOT READY: fix the first FAIL, then run again")
    sys.exit(0 if green else 1)
