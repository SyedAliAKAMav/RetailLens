SELECT 'session grain preserved' AS check_name, (SELECT COUNT(*) FROM session_fact)=(SELECT COUNT(*) FROM sessions) AS passed
UNION ALL SELECT 'revenue reconciles', (SELECT SUM(revenue_pence) FROM session_fact)=(SELECT SUM(quantity*unit_price_pence) FROM orders)
UNION ALL SELECT 'purchased items available', NOT EXISTS(SELECT 1 FROM orders o JOIN sessions s USING(session_id) JOIN availability a ON a.day=s.day AND a.product_id=o.product_id WHERE a.in_stock=0)
UNION ALL SELECT 'customer created before session', NOT EXISTS(SELECT 1 FROM sessions s JOIN customers c USING(customer_id) WHERE s.day<c.joined_date)
UNION ALL SELECT 'no foreign key violations', NOT EXISTS(SELECT 1 FROM pragma_foreign_key_check)
UNION ALL SELECT 'no missing dates', (SELECT COUNT(DISTINCT day) FROM sessions)=189;
