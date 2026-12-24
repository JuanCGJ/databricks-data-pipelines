-- P001.4 Validate · 3 of 6
-- ✍ Return the rows with a bad invoice number. Replace ____ with the whole WHERE clause.
--   A good invoice_no is an optional C followed by exactly 6 digits, and nothing else.
--   This also catches the adjustment invoices (A...) that 03_cleaning must drop.
-- Cheat sheet: §4.4 (singular tests), §2.10 (RLIKE patterns)

SELECT *
FROM {{ source('silver', 'sales') }}
WHERE invoice_no NOT RLIKE '^C?[0-9]{6}$'  