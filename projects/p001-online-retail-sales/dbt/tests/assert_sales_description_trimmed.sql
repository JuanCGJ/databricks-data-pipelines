-- P001.4 Validate · 2 of 6 · ⚙ Complete: this is the pattern of a singular test
-- The query returns the BAD rows. 0 rows = PASS, 1 or more = FAIL.
-- Rule: a description has no spaces at the start or the end (a real bug we fixed in step 3).

SELECT *
FROM {{ source('silver', 'sales') }}
WHERE description <> trim(description)
