# Branch protection: what each setting means

ops/branch_protection.json is the exact body GitHub takes for
"PUT /repos/OWNER/REPO/branches/main/protection" (Settings > Branches > Add rule does the same thing).

| Setting | What GitHub does |
|---|---|
| required_status_checks.contexts | Each name is a check that must report "success" on the PR. A check that is missing, "pending", "failure", "cancelled", "neutral" or "skipped" blocks the merge. Names must match the job names exactly, capital letters included. |
| required_status_checks.strict | true = the PR branch must be up to date with main before merging. |
| enforce_admins | false = admins can merge even when checks fail. true = the rules apply to admins too. |
| required_pull_request_reviews.required_approving_review_count | How many approvals the PR needs. null for the whole block = no reviews needed. |
| allow_force_pushes | true = someone can rewrite main's history. |
| allow_deletions | true = someone can delete main. |

The check names our workflow reports are the job names in .github/workflows/pre-pr.yml.
