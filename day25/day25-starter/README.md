# Day 25 starter: monitor the store assistant and make main safe

The client says: "Last night the bill went up and answers got slow. Nobody could tell why."
Today you build the monitor page and alerts, then make sure a bad prompt can never reach the stores again.
The assistant runs on gpt-4.1-mini with your VM's Azure key (scripts.run_golden --live).
Tests, the eval gate and GitHub use a stand-in model (src/standin.py), so the numbers are the same on every run.

## Set up
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python -m pytest

## Folders
| Path | What it holds |
|---|---|
| src/assistant.py, src/standin.py, src/llm.py, src/clock.py | The store assistant, its stand-in model and the gpt-4.1-mini call. Given. |
| src/logs.py | Log lines and traces. Given. |
| src/monitor.py | Challenge A: dashboard numbers and alerts |
| src/prepr.py | The pre-PR check. Given. |
| src/release.py, src/incident.py | Stretch S1 and S3 |
| app/monitor_app.py | The monitor page (Streamlit). Given. |
| config/ | app.json (model, prompt version), alerts.json, prepr.json, environments.json, eval_baseline.json, prices.json |
| prompts/ | answer_v1.md (approved), answer_v2.md (a teammate's new prompt) |
| data/ | store_facts.csv (62 stores, July 2015), golden.csv (20 golden questions) |
| logs/ | Log files. incident_night.jsonl is the night of 30-31 Dec. |
| ops/ | branch_protection.json and .md (Challenge B), sample_prs.json (stretch) |
| docs/runbook.md | What to do when production goes wrong (stretch) |
| .github/ | workflows/pre-pr.yml, and the team's two SKILL.md skills from Day 11 |
| tools/notify.py | Sends an alert to the team chat |
| lab_day25.py, day25_quiz.html | Readiness Arena |

## Run
    python -m scripts.run_golden
    python -m scripts.run_golden --live
    python -m scripts.run_golden --live --prompt v2
    python -m scripts.monitor_report
    python -m scripts.monitor_report logs/live.jsonl
    python -m scripts.monitor_report logs/incident_night.jsonl
    python -m streamlit run app/monitor_app.py
    python -m scripts.eval_gate
    python -m scripts.scan_secrets src app config prompts
    python -m scripts.check_docs
    python -m scripts.pre_pr
    python -m scripts.promote status
    python -m scripts.check_merge
    python -m scripts.incident_report
    python -m scripts.check_ready
