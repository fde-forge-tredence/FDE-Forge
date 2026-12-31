# Which stores should I focus on this week, and why? (sample team answer)

**Our definition of focus** (agreed with the client in the simulation): the 5 stores whose sales per open day fell most
in the 4 weeks up to the end of this week, compared with the same 4 weeks one year earlier (364 days back, so weekdays match).
Only stores with at least 20 open days in both windows. "This week" ends on 2015-07-31, the last day in the data.

Run: `python -m scripts.capstone_sql --week-end 2015-07-31` -> `Capstone checks: 6 of 6 passed`

| Store | Sales per day now | A year ago | Change | Why (from the data) |
|---|---|---|---|---|
| 91 | 4728 | 6638 | -28.8% | Same promo days (10 vs 10). Competitor opening date unknown. |
| 40 | 4464 | 5360 | -16.7% | Same promo days. Competitor opening date unknown. |
| 216 | 6534 | 7610 | -14.1% | Same promo days. Competitor opening date unknown. |
| 185 | 6429 | 6983 | -7.9% | Same promo days. A competitor opened in 2015-05. |
| 1 | 4409 | 4523 | -2.5% | Same promo days. Competitor open both years. |

**What this shows:** where sales per day fell. **What it does not show:** why. Promo days were the same, so promos do not
explain the drop. Store 185's new competitor is a lead to check, not a cause (association, not proof).

**What we would ask the client next:** is a fall vs last year the right trigger, or a fall vs forecast (KPI definitions,
"Below forecast")? We have no forecast table yet (Day 23).
