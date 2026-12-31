"""Challenge B (client request): stop v2 for good. Protect main and roll prod back."""
import json
from pathlib import Path

from scripts import check_ready

ROOT = Path(__file__).resolve().parent.parent


def test_b1_branch_protection_matches_workflow():
    assert check_ready.check("R8")


def test_b2_prod_rolled_back_with_a_reason():
    envs = json.loads((ROOT / "config" / "environments.json").read_text(encoding="utf-8"))
    assert envs["prod"]["prompt_version"] == "v1"
    audit = ROOT / "logs" / "audit.jsonl"
    lines = [json.loads(x) for x in audit.read_text(encoding="utf-8").splitlines() if x.strip()] if audit.exists() else []
    assert any(a["action"] == "rollback" and a["env"] == "prod" and a["from_version"] == "v2"
               and a["to_version"] == "v1" and len(a["reason"].split()) >= 3 for a in lines)


def test_b3_github_evidence_saved():
    for name in ["protection.png", "pr_blocked.png"]:
        f = ROOT / "results" / name
        assert f.exists() and f.stat().st_size > 1000, f"results/{name}"
