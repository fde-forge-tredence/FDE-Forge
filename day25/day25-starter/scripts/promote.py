"""Given. Move a prompt version through dev -> staging -> prod, or roll prod back. Every change is audited.

Run:  python -m scripts.promote status
      python -m scripts.promote set dev v2 --reason "try the new prompt"
      python -m scripts.promote promote dev staging --reason "eval gate passed"
      python -m scripts.promote rollback prod v1 --reason "cost up 6 times, wrong numbers"
Rules:
  - set only works on dev.
  - promote only moves a version one step up (dev -> staging, staging -> prod), and only if
    results/eval_report.json says that version PASSED the eval gate.
  - rollback works on any environment, with no gate: getting back to safe must be fast.
  - every change needs --reason and adds one line to logs/audit.jsonl (who, when, what, why).
"""
import getpass
import json
import sys
from datetime import datetime

from src import assistant

ROOT = assistant.ROOT
ENVS = ROOT / "config" / "environments.json"
AUDIT = ROOT / "logs" / "audit.jsonl"
ORDER = ["dev", "staging", "prod"]


def audit(action, env, old, new, reason):
    line = {"ts": datetime.now().isoformat(timespec="seconds"), "who": getpass.getuser(), "action": action,
            "env": env, "from_version": old, "to_version": new, "reason": reason}
    AUDIT.parent.mkdir(exist_ok=True)
    with AUDIT.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line) + "\n")
    print(f"AUDIT {line['ts']} {line['who']} {action} {env}: {old} -> {new} ({reason})")


def main(argv):
    envs = json.loads(ENVS.read_text(encoding="utf-8"))
    if not argv or argv[0] == "status":
        for e in ORDER:
            print(f"{e:8s} prompt {envs[e]['prompt_version']}  model {envs[e]['model']}")
        return 0
    if "--reason" not in argv:
        print("Every change needs --reason \"why\".")
        return 1
    reason = argv[argv.index("--reason") + 1]
    action, a, b = argv[0], argv[1], argv[2]
    if action == "set":
        if a != "dev":
            print("set only works on dev. Use promote to move a version up.")
            return 1
        old, envs["dev"]["prompt_version"] = envs["dev"]["prompt_version"], b
        target, new = "dev", b
    elif action == "promote":
        if ORDER.index(b) != ORDER.index(a) + 1:
            print(f"Can only promote one step: {a} -> {ORDER[ORDER.index(a) + 1] if a != 'prod' else '(none)'}")
            return 1
        version = envs[a]["prompt_version"]
        report_file = ROOT / "results" / "eval_report.json"
        report = json.loads(report_file.read_text(encoding="utf-8")) if report_file.exists() else {}
        if report.get("prompt_version") != version or not report.get("passed"):
            print(f"BLOCKED: no passing eval report for {version}. Set it in config/app.json and run python -m scripts.eval_gate.")
            return 1
        old, envs[b]["prompt_version"] = envs[b]["prompt_version"], version
        target, new = b, version
    elif action == "rollback":
        old, envs[a]["prompt_version"] = envs[a]["prompt_version"], b
        target, new = a, b
    else:
        print(__doc__)
        return 1
    ENVS.write_text(json.dumps(envs, indent=2) + "\n", encoding="utf-8")
    audit(action, target, old, new, reason)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
