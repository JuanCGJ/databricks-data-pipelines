-- P001.4 Validate · 6 of 6
-- ✍ Fail when silver has fewer than 500,000 rows. Replace ____ with the whole query.
--   Why: every other test passes on an EMPTY table (no rows = no bad rows). This one catches a broken load.
--   Show the total as row_count.
-- Cheat sheet: §4.1 (source), §4.6 (test a total)

SELECT count(*) as row_count
FROM {{ source('silver', 'sales') }}
HAVING count(*) < 500000