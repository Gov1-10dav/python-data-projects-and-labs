CREATE TABLE IF NOT EXISTS staging_receipts (
    customer_id String,
    date_time DateTime64(3, 'UTC'),
    name String,
    amount Float64,
    quantity Float64,
    synthetic_user_id String,
    is_marketplace UInt8,
    receipt_id String
)
ENGINE = MergeTree
ORDER BY (date_time, customer_id, receipt_id);
