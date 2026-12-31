-- Day 21, A5. Sales per open day by state holiday type, all dates.
SELECT StateHoliday AS state_holiday,
       ROUND(AVG(Sales), 2) AS sales_per_day,
       COUNT(*) AS store_days
FROM open_days
GROUP BY StateHoliday
ORDER BY StateHoliday
