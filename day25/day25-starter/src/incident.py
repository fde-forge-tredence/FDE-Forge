"""Stretch S3: what happened on the night of 30-31 Dec?

Read logs/incident_night.jsonl and return the facts the runbook and the client need.
"""
from src import monitor  # noqa: F401  (used in S3)


def incident_summary(path) -> dict:
    """S3. The facts of the incident, from the log file at path.

    Return a dict with exactly these keys:
      "change_ts"            time of the first request on the new prompt version, "YYYY-MM-DDTHH:MM:SS" (str)
      "from_version"         the version before the change (str)
      "to_version"           the version after the change (str)
      "cost_per_q_before"    cost per question before the change, 6 decimals (float)
      "cost_per_q_after"     cost per question after the change, 6 decimals (float)
      "p95_before"           p95 time before, whole ms (int)
      "p95_after"            p95 time after, whole ms (int)
      "errors_after"         errors after the change (int)
      "wrong_stores"         the stores that got a wrong number, each once, smallest first (list of int)
      "extra_cost_usd"       (cost_per_q_after - cost_per_q_before) x requests after the change, 4 decimals
    """
    # S3: your code goes here
    raise NotImplementedError("S3")
