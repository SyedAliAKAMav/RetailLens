-- First observed purchase, identified buyers only. Exclude incomplete December.
WITH purchases AS (
 SELECT DISTINCT customer_id, substr(day,1,7) AS month FROM session_fact
 WHERE customer_id IS NOT NULL AND order_id IS NOT NULL AND day<'2026-12-01'
), firsts AS (SELECT customer_id, MIN(month) AS cohort FROM purchases GROUP BY customer_id),
 sizes AS (SELECT cohort,COUNT(*) AS cohort_size FROM firsts GROUP BY cohort),
 activity AS (SELECT f.cohort, (CAST(substr(p.month,1,4) AS INTEGER)-CAST(substr(f.cohort,1,4) AS INTEGER))*12 + CAST(substr(p.month,6,2) AS INTEGER)-CAST(substr(f.cohort,6,2) AS INTEGER) AS month_index,COUNT(*) AS active FROM purchases p JOIN firsts f USING(customer_id) GROUP BY f.cohort,month_index)
SELECT a.cohort,a.month_index,s.cohort_size,a.active,1.0*a.active/s.cohort_size AS retention FROM activity a JOIN sizes s USING(cohort) ORDER BY cohort,month_index;
