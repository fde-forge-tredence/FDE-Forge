-- Day 21 capstone: "Which of my stores should I focus on this week, and why?"
-- Our definition of focus (agreed with the client): the 5 stores whose sales per open day fell most
-- in the 4 weeks up to :week_end, compared with the same 4 weeks one year earlier (364 days back,
-- so weekdays match). Only stores with at least 20 open days in both windows, so a store that was
-- missing last year is not ranked on thin data.
-- Run it with: python -m scripts.capstone_sql --week-end 2015-07-31
WITH now_w AS (
    SELECT Store, AVG(Sales) AS per_day, COUNT(*) AS days, SUM(Promo) AS promo_days
    FROM open_days
    WHERE Date BETWEEN date(:week_end, '-27 days') AND :week_end
    GROUP BY Store
),
last_w AS (
    SELECT Store, AVG(Sales) AS per_day, COUNT(*) AS days, SUM(Promo) AS promo_days
    FROM open_days
    WHERE Date BETWEEN date(:week_end, '-391 days') AND date(:week_end, '-364 days')
    GROUP BY Store
)
SELECT n.Store,
       ROUND(n.per_day, 0) AS sales_per_day_now,
       ROUND(l.per_day, 0) AS sales_per_day_last_year,
       ROUND(100.0 * (n.per_day / l.per_day - 1), 1) AS change_pct,
       'Sales per day ' || ROUND(100.0 * (n.per_day / l.per_day - 1), 1) || '% vs the same 4 weeks last year; promo days '
         || n.promo_days || ' now vs ' || l.promo_days || ' last year; competitor '
         || CASE WHEN s.CompetitionSince IS NULL THEN 'opening date unknown'
                 WHEN s.CompetitionSince > substr(date(:week_end, '-364 days'), 1, 7) THEN 'opened since last year (' || s.CompetitionSince || ')'
                 ELSE 'open both years' END AS reason
FROM now_w AS n
JOIN last_w AS l ON l.Store = n.Store
JOIN stores AS s ON s.Store = n.Store
WHERE n.days >= 20 AND l.days >= 20
ORDER BY change_pct ASC
LIMIT 5
