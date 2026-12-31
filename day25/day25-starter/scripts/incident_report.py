"""Given. The facts of the 30-31 Dec incident, for your runbook and the client.

Run:  python -m scripts.incident_report
"""
from src import assistant, incident, monitor

if __name__ == "__main__":
    facts = incident.incident_summary(assistant.ROOT / "logs" / "incident_night.jsonl")
    for k, v in facts.items():
        print(f"{k:18s} {monitor.show(v)}")
