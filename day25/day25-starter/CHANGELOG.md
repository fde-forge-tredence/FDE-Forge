# Changelog

Newest first. Every entry says what changed, the eval result and how to roll it back.

## v2 (rejected, 31 Dec)
Sends the whole store facts table with a longer style guide. Timeout cut to 2340 ms.
Eval: cost per question up 571%, p95 up 81%, 3 wrong numbers. Reached prod on 30 Dec by a direct push.
Rollback: python -m scripts.promote rollback prod v1 --reason "<why>"

## v1 (approved, 21 Dec)
Sends only the asked store's facts line. Eval: 20 of 20 right, cost per question 0.000089, p95 1310 ms.
