-- Dibangun ulang penuh setiap dijalankan, sehingga aman diulang (idempotent).
CREATE OR REPLACE TEMP VIEW stg AS
SELECT * FROM read_parquet('{valid_glob}', hive_partitioning = false);

CREATE OR REPLACE TABLE dim_date AS
SELECT DISTINCT
    CAST(strftime(invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
    CAST(invoice_date AS DATE) AS full_date,
    year(invoice_date) AS year,
    month(invoice_date) AS month,
    day(invoice_date) AS day,
    dayname(invoice_date) AS day_name
FROM stg;

CREATE OR REPLACE TABLE dim_country AS
SELECT row_number() OVER (ORDER BY country) AS country_key, country AS country_name
FROM (SELECT DISTINCT country FROM stg);

CREATE OR REPLACE TABLE dim_customer AS
SELECT row_number() OVER (ORDER BY customer_id) AS customer_key, customer_id
FROM (SELECT DISTINCT customer_id FROM stg);

CREATE OR REPLACE TABLE dim_product AS
SELECT row_number() OVER (ORDER BY stock_code) AS product_key, stock_code, description
FROM (
    SELECT upper(stock_code) AS stock_code,
           coalesce(arg_max(description, invoice_date), 'UNKNOWN') AS description
    FROM stg
    GROUP BY upper(stock_code)
);

CREATE OR REPLACE TABLE fact_sales AS
SELECT
    CAST(strftime(s.invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
    c.customer_key,
    p.product_key,
    n.country_key,
    s.invoice_no,
    s.invoice_date AS invoice_ts,
    s.quantity,
    s.unit_price,
    s.quantity * s.unit_price AS revenue
FROM stg s
JOIN dim_customer c ON c.customer_id = s.customer_id
JOIN dim_product p ON p.stock_code = upper(s.stock_code)
JOIN dim_country n ON n.country_name = s.country;