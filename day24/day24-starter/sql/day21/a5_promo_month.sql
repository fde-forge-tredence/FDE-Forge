-- Day 21, A5. Sales per open day on promo days and on other days, month by month, in 2015.
SELECT substr(Date, 1, 7) AS month,
       ROUND(AVG(CASE WHEN Promo = 1 THEN Sales END), 2) AS promo_per_day,
       ROUND(AVG(CASE WHEN Promo = 0 THEN Sales END), 2) AS plain_per_day
FROM open_days
WHERE Date BETWEEN '2015-01-01' AND '2015-12-31'
GROUP BY month
ORDER BY month
