-- Schema for AI Business Intelligence Analyst
-- This file is for reference; the actual schema is created dynamically in sql_engine.py

CREATE TABLE IF NOT EXISTS sales_data (
    row_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        TEXT,
    order_date      TEXT,
    customer_id     TEXT,
    product_name    TEXT,
    category        TEXT,
    sales           REAL,
    quantity        INTEGER,
    profit          REAL,
    region          TEXT,
    state           TEXT,
    city            TEXT,
    segment         TEXT,
    discount        REAL,
    churn           INTEGER
);
