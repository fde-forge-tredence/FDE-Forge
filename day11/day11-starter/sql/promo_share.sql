-- Share of open days with a daily promo, per store type, in 2015.
-- Written in a hurry by the data team. Not reviewed.
-- Run it with: run_query("promo_share", {}, conn)
SELECT StoreType, SUM(Promo) / COUNT(*) * 100 AS promo_share
FROM store_days
WHERE Date LIKE '2015%'
GROUP BY StoreType
