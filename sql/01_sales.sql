-- Grain: one row per week and channel. Gross sales before returns, in pence.
SELECT CASE WHEN day >= '2026-11-30' THEN 'Current' ELSE 'Previous' END AS period,
 channel, COUNT(*) AS sessions, COUNT(order_id) AS orders, SUM(revenue_pence) AS revenue_pence,
 1.0*COUNT(order_id)/COUNT(*) AS conversion,
 1.0*SUM(revenue_pence)/NULLIF(COUNT(order_id),0) AS aov_pence
FROM session_fact WHERE day BETWEEN '2026-11-23' AND '2026-12-06'
GROUP BY period,channel ORDER BY period,channel;
