-- Sales per open day, month by month, for one store.
-- Written in a hurry by the data team. Not reviewed.
-- Run it with: run_query("store_month_sales", {"store": 1}, conn)
SELECT *, SUM(Sales) / COUNT(*) AS sales_per_day
FROM store_days
WHERE Store = :store AND Date >= '2015-1-1'
GROUP BY substr(Date, 1, 7)
