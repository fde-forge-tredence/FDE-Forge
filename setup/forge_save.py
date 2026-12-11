"""Tredence GenAI Nov26 — save your Python lab result for the dashboard.

Put this file next to your lab code, then at the end of your lab:

    from forge_save import Lab
    lab = Lab(name="Anil", day=9, title="RAG over Rossmann FAQ")

    # ... your basic task code ...
    lab.level("basic", done=True, output={"answer": answer}, tests=(4, 4), tries=1)

    # ... your stretch task code ...
    lab.level("stretch", done=True, output={"top_k": 5, "accuracy": 0.82})

    # ... challenge (skip if not attempted) ...
    lab.level("challenge", done=False)

    lab.llm(calls=12, tokens=5400, cost_usd=0.003)      # optional, for LLM labs
    lab.save(hints_used=0, confidence=4, learned="Chunk size changes answers a lot")

This writes  anil_d09_python.json  in the current folder. Then run:  python devpro.py push
"""
import json
import time
from pathlib import Path

LEVELS = ("basic", "stretch", "challenge")


class Lab:
    def __init__(self, name, day, title=""):
        self.name, self.day, self.title = str(name).strip(), int(day), title
        self.levels = {}
        self._llm = None
        self._t = time.time()

    def level(self, name, done=True, output=None, tests=None, tries=1, notes=""):
        """Record one level. output = any small dict/list/str showing your result.
        tests = (passed, total) if your lab has checks. tries = how many runs it took to get it right."""
        if name not in LEVELS:
            raise ValueError(f"level must be one of {LEVELS}")
        now = time.time()
        entry = {"done": bool(done), "time_min": round((now - self._t) / 60, 1), "tries": int(tries)}
        self._t = now
        if output is not None:
            text = json.dumps(output, default=str)
            entry["output"] = output if len(text) < 20000 else text[:20000] + "…(trimmed)"
        if tests:
            entry["tests_passed"], entry["tests_total"] = int(tests[0]), int(tests[1])
        if notes:
            entry["notes"] = notes
        self.levels[name] = entry
        return self

    def llm(self, calls=0, tokens=0, cost_usd=0.0, model=""):
        self._llm = {"calls": calls, "tokens": tokens, "cost_usd": cost_usd, "model": model}
        return self

    def save(self, hints_used=0, confidence=None, learned="", folder="."):
        data = {"name": self.name, "day": self.day, "type": "python", "lab": self.title,
                "levels": {k: self.levels.get(k, {"done": False}) for k in LEVELS},
                "hints_used": int(hints_used), "confidence": confidence, "learned": learned,
                "saved_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        if self._llm:
            data["llm"] = self._llm
        first = self.name.split()[0].lower() if self.name else "me"
        path = Path(folder) / f"{first}_d{self.day:02d}_python.json"
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        done = [k for k in LEVELS if data["levels"][k].get("done")]
        print(f"✓ Saved {path}  (levels done: {', '.join(done) or 'none'})  →  now run: python devpro.py push")
        return path
