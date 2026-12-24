-- P001.4 Validate · 5 of 6
-- ✍ Return the invoice lines that appear more than once. Replace ____ with the whole query.
--   Two rows are duplicates when these 8 columns are equal:
--     invoice_no, stock_code, description, quantity, invoice_date, unit_price, customer_id, country
--   Show the 8 columns and how many copies there are, as copies.
-- Cheat sheet: §4.1 (source), §4.5 (duplicates)


SELECT invoice_no, 
        stock_code, 
        description, 
        quantity, 
        invoice_date, 
        unit_price, 
        customer_id, 
        country, 
        COUNT(*) AS copies
FROM {{ source('silver', 'sales') }}
GROUP BY invoice_no, stock_code, description, quantity, invoice_date, unit_price, customer_id, country
HAVING COUNT(*) > 1