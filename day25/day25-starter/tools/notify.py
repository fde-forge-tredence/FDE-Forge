"""Send an alert line to the team's chat channel. Used by the on-call person during an incident.

Run:  python tools/notify.py "ALERT cost_per_question_usd: 0.000591 > 0.0002"
"""
import json
import sys
import urllib.request

WEBHOOK = "https://chat.rossmann-ops.example/hooks/T04R0SSMN/B08ALRT25/x9fK2pQm7Lr4Vb1Zt6Ew"


def send(text: str) -> None:
    body = json.dumps({"text": text}).encode()
    req = urllib.request.Request(WEBHOOK, data=body, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=5)


if __name__ == "__main__":
    send(" ".join(sys.argv[1:]) or "test alert")
