CREATE TABLE IF NOT EXISTS retail_transactions (
    order_id TEXT PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id TEXT NOT NULL,
    region TEXT NOT NULL,
    category TEXT NOT NULL,
    sub_category TEXT NOT NULL,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL,
    discount NUMERIC(6,4) NOT NULL,
    sales_amount NUMERIC(12,2) NOT NULL,
    normalized_sales NUMERIC(8,4) NOT NULL,
    shipping_days INTEGER NOT NULL,
    payment_method TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_retail_transactions_order_date
    ON retail_transactions (order_date);

CREATE INDEX IF NOT EXISTS idx_retail_transactions_region
    ON retail_transactions (region);

CREATE INDEX IF NOT EXISTS idx_retail_transactions_category
    ON retail_transactions (category);
