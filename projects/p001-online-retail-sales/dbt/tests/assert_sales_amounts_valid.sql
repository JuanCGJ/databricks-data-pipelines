-- P001.4 Validate · 4 of 6
-- ✍ Return the rows with an impossible amount. Replace ____ with the whole query (SELECT, FROM, WHERE).
--   A row is bad when ANY of these is true:
--     unit_price is zero or negative
--     it is a cancellation and its quantity is NOT negative
--     it is NOT a cancellation and its quantity is NOT positive
-- Cheat sheet: §4.1 (source), §4.4 (singular tests, several rules)

SELECT * 
FROM {{ source('silver', 'sales') }}
WHERE unit_price <= 0
    OR (is_cancelled AND quantity >= 0)
    OR (NOT is_cancelled AND quantity <= 0)

