"""Given. Which of the sample pull requests may merge into main under ops/branch_protection.json?

Run:  python -m scripts.check_merge
"""
import json

from src import assistant, release

if __name__ == "__main__":
    ops = assistant.ROOT / "ops"
    protection = json.loads((ops / "branch_protection.json").read_text(encoding="utf-8"))
    prs = json.loads((ops / "sample_prs.json").read_text(encoding="utf-8"))
    for pr in prs:
        reasons = release.can_merge(pr, protection)
        verdict = "MERGE OK" if not reasons else "BLOCKED: " + "; ".join(reasons)
        print(f"PR #{pr['number']} {pr['title'][:44]:44s} {verdict}")
