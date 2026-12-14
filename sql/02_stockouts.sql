-- Baseline: prior four weeks of in-stock sessions, same SKU, channel and weekday.
-- Revenue per session includes non-buyers. Require at least 25 historical sessions.
WITH baseline AS (
 SELECT product_id,channel,strftime('%w',day) AS weekday,COUNT(*) AS n,
  AVG(1.0*revenue_pence) AS expected_rps
 FROM session_fact WHERE day BETWEEN '2026-11-02' AND '2026-11-29' AND in_stock=1
 GROUP BY product_id,channel,weekday HAVING COUNT(*)>=25
), target AS (
 SELECT f.*,b.n,b.expected_rps FROM session_fact f LEFT JOIN baseline b
 ON f.product_id=b.product_id AND f.channel=b.channel AND strftime('%w',f.day)=b.weekday
 WHERE f.day BETWEEN '2026-11-30' AND '2026-12-06' AND f.in_stock=0
)
SELECT p.name,t.channel,COUNT(*) AS exposed_sessions,COUNT(expected_rps) AS matched_sessions,
 SUM(expected_rps) AS expected_pence,
 SUM(CASE WHEN expected_rps IS NOT NULL THEN revenue_pence ELSE 0 END) AS observed_pence,
 SUM(CASE WHEN expected_rps IS NOT NULL THEN expected_rps-revenue_pence ELSE 0 END) AS gap_pence
FROM target t JOIN products p USING(product_id) GROUP BY p.name,t.channel ORDER BY gap_pence DESC;
