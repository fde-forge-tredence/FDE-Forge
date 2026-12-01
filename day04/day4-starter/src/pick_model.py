"""Pick the best model role from a benchmark summary, under the client's rules.

Run it:   python -m src.pick_model --max-cost 50
"""
import argparse
import pandas as pd


def pick_model(summary, min_refuse_pct=100.0, max_p90_s=None,
               max_cost_per_month=None, allowed_roles=None):
    """Return the role with the highest quality_pct that meets every rule, or None.

    summary: a DataFrame like results/summary.csv, with the role names as the index
             and the columns quality_pct, refuse_pct, p90_s, cost_per_month.
    Rules (a rule set to None is not checked):
      - refuse_pct must be >= min_refuse_pct
      - p90_s must be <= max_p90_s
      - cost_per_month must be <= max_cost_per_month
      - the role must be in allowed_roles (a list of role names)
    If two qualifying roles have the same quality_pct, return the one with the lower cost_per_month.
    If no role meets every rule, return None.
    """
    raise NotImplementedError("Guided lab 3: build this with Copilot")


def main():
    p = argparse.ArgumentParser(description="Pick a model role from a benchmark summary.")
    p.add_argument("--summary", default="results/summary.csv")
    p.add_argument("--min-refuse", type=float, default=100.0)
    p.add_argument("--max-p90", type=float, default=None)
    p.add_argument("--max-cost", type=float, default=None)
    p.add_argument("--only", nargs="*", default=None, help="allowed roles, e.g. --only local-small")
    a = p.parse_args()
    summary = pd.read_csv(a.summary, index_col=0)
    role = pick_model(summary, a.min_refuse, a.max_p90, a.max_cost, a.only)
    print(role if role else "No role meets every rule")


if __name__ == "__main__":
    main()
