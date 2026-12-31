-- Day 21, A5. Sales per open day for each store type in 2015.
SELECT s.StoreType AS store_type,
       ROUND(AVG(d.Sales), 2) AS sales_per_day,
       COUNT(*) AS store_days
FROM open_days AS d
JOIN stores AS s ON s.Store = d.Store
WHERE d.Date BETWEEN '2015-01-01' AND '2015-12-31'
GROUP BY s.StoreType
ORDER BY s.StoreType
