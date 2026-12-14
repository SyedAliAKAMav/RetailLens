-- Transparent RFM rules, identified buyers only; descriptive, not predictive CLV.
WITH rfm AS (
 SELECT customer_id, CAST(julianday('2026-12-06')-julianday(MAX(day)) AS INTEGER) AS recency,
 COUNT(order_id) AS frequency, SUM(revenue_pence) AS monetary
 FROM session_fact WHERE order_id IS NOT NULL AND customer_id IS NOT NULL GROUP BY customer_id
), tagged AS (SELECT *,CASE WHEN recency>60 THEN 'At risk' WHEN frequency>=4 AND monetary>=12000 THEN 'High value' WHEN frequency=1 AND recency<=30 THEN 'New / one-time' ELSE 'Regular' END AS segment FROM rfm)
SELECT segment,COUNT(*) AS customers,AVG(recency) AS avg_recency,AVG(frequency) AS avg_frequency,SUM(monetary) AS revenue_pence FROM tagged GROUP BY segment ORDER BY customers DESC;
