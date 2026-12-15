-- Descriptive RFM; as of 6 Dec, across all observed history; not predicted CLV.
WITH rfm AS (
 SELECT f.customer_id,CAST(julianday('2026-12-06')-julianday(MAX(day)) AS INTEGER) recency,COUNT(order_id) frequency,SUM(revenue_pence) monetary
 FROM session_fact f JOIN customers c USING(customer_id) WHERE order_id IS NOT NULL AND (?='All' OR c.acquisition_channel=?) GROUP BY f.customer_id
), tagged AS (
 SELECT *,CASE WHEN recency>60 THEN 'At risk' WHEN frequency>=4 AND monetary>=12000 THEN 'High value' WHEN frequency=1 AND recency<=30 THEN 'New / one-time' ELSE 'Regular' END segment FROM rfm
)
SELECT segment,COUNT(*) customers,ROUND(AVG(recency),1) avg_recency,ROUND(AVG(frequency),2) avg_frequency,SUM(monetary) revenue_pence FROM tagged GROUP BY segment ORDER BY customers DESC;
