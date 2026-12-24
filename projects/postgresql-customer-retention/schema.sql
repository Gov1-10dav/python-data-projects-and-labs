CREATE TEMP TABLE orders (
    user_id text NOT NULL,
    order_id text PRIMARY KEY,
    order_time bigint NOT NULL,
    order_cost double precision NOT NULL,
    success_order_flg boolean NOT NULL
) ON COMMIT DROP;
