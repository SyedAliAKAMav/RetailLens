-- Shared reporting grain: one row per session; category = viewed SKU, not purchased SKU.
-- Parameters: start, end, channel twice, session source twice, viewed category twice.
WITH scoped AS (
 SELECT * FROM session_fact WHERE day BETWEEN ? AND ?
 AND (?='All' OR channel=?) AND (?='All' OR source=?) AND (?='All' OR category=?)
)
