SELECT
    user_id,

    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,

    COUNT(*) AS total_orders,

    SUM(is_delivered) AS delivered_orders,

    SUM(is_cancelled) AS cancelled_orders,

    SUM(has_promo) AS promotional_orders,

    ROUND(
        SUM(
            CASE WHEN is_delivered = 1
                THEN total_amount ELSE 0 END
        ), 2
    ) AS total_customer_spend,

    ROUND(
        AVG(
            CASE WHEN is_delivered = 1
                THEN total_amount END
        ), 2
    ) AS avg_order_value,

    DATEDIFF(
        MAX(order_date),
        MIN(order_date)
    ) AS customer_activity_days,

    CASE
        WHEN SUM(is_delivered) > 1
            THEN 'Repeat customer'
        WHEN SUM(is_delivered) = 1
            THEN 'One-time customer'
        ELSE 'No completed purchase'
    END AS customer_type

FROM {{ ref('fct_orders') }}

WHERE user_id IS NOT NULL

GROUP BY user_id