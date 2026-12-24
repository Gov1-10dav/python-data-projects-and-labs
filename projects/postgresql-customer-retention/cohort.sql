-- PostgreSQL. Одна строка результата на дату старта когорты.
WITH daily_orders AS (
    -- Одна строка на клиента в день. Все заказы участвуют в истории.
    SELECT
        user_id,
        (TO_TIMESTAMP(order_time) AT TIME ZONE 'UTC')::date AS order_date,
        COALESCE(SUM(order_cost) FILTER (WHERE success_order_flg IS TRUE), 0) AS daily_gmv
    FROM orders
    GROUP BY user_id, 2
),
previous_days AS (
    SELECT *,
        LAG(order_date) OVER (PARTITION BY user_id ORDER BY order_date) AS prev_date
    FROM daily_orders
),
marked_days AS (
    SELECT *,
        CASE
            WHEN prev_date IS NULL THEN 'new'
            WHEN order_date - prev_date > 90 THEN 'reactivated'
        END AS event_type
    FROM previous_days
),
assigned_days AS (
    -- Последняя дата старта переносится на следующие дни того же клиента.
    SELECT *,
        MAX(CASE WHEN event_type IS NOT NULL THEN order_date END) OVER (
            PARTITION BY user_id
            ORDER BY order_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cohort_date
    FROM marked_days
),
user_periods AS (
    SELECT
        user_id,
        cohort_date,
        MAX(event_type) AS cohort_type,
        SUM(daily_gmv) FILTER (WHERE order_date < cohort_date + 360) AS period_gmv
    FROM assigned_days
    GROUP BY user_id, cohort_date
)
SELECT
    cohort_date AS date,
    COALESCE(SUM(period_gmv) FILTER (WHERE cohort_type = 'new'), 0) AS gmv360d_new,
    COALESCE(SUM(period_gmv) FILTER (WHERE cohort_type = 'reactivated'), 0) AS gmv360d_reactivated,
    COUNT(*) FILTER (WHERE cohort_type = 'new') AS users_count_new,
    COUNT(*) FILTER (WHERE cohort_type = 'reactivated') AS users_count_reactivated
FROM user_periods
GROUP BY cohort_date
ORDER BY cohort_date;
