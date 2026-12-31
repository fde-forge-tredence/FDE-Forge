"""Stretch S1: may this pull request be merged into main?

GitHub decides this from the branch protection settings. This function makes the
same decision on your laptop, so you can test your settings before you switch them on.
"""


def can_merge(pr: dict, protection: dict) -> list[str]:
    """S1. Return the reasons this PR is blocked. An empty list means it may merge.

    pr:          {"number", "author_is_admin", "up_to_date", "approvals", "checks": {name: status}}
    protection:  the same shape as ops/branch_protection.json.
    The rules are GitHub's. Read ops/branch_protection.md before you start.
    """
    # S1: your code goes here
    raise NotImplementedError("S1")
