-- Identified purchasers; first observed purchase across all channels. November is last complete month.
WITH purchases AS (
 SELECT DISTINCT f.customer_id,substr(f.day,1,7) month
 FROM session_fact f JOIN customers c USING(customer_id)
 WHERE f.order_id IS NOT NULL AND f.day<'2026-12-01' AND (?='All' OR c.acquisition_channel=?)
), firsts AS (SELECT customer_id,MIN(month) cohort FROM purchases GROUP BY customer_id),
sizes AS (SELECT cohort,COUNT(*) cohort_size FROM firsts GROUP BY cohort),
months AS (SELECT DISTINCT month FROM purchases),
calendar AS (SELECT cohort,cohort_size,month FROM sizes CROSS JOIN months WHERE month>=cohort),
activity AS (SELECT f.cohort,p.month,COUNT(*) active FROM purchases p JOIN firsts f USING(customer_id) GROUP BY f.cohort,p.month)
SELECT c.cohort, (CAST(substr(c.month,1,4) AS INTEGER)-CAST(substr(c.cohort,1,4) AS INTEGER))*12+CAST(substr(c.month,6,2) AS INTEGER)-CAST(substr(c.cohort,6,2) AS INTEGER) month_index,c.cohort_size,COALESCE(a.active,0) active,1.0*COALESCE(a.active,0)/c.cohort_size retention
FROM calendar c LEFT JOIN activity a ON a.cohort=c.cohort AND a.month=c.month ORDER BY c.cohort,month_index;
