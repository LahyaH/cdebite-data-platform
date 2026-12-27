SELECT
    s.session_id,
    s.user_id,
    s.order_id,
    s.session_date,
    s.city,
    s.device_platform,
    s.promo_code,

    s.total_events,
    s.session_duration_seconds,

    s.opened_app,
    s.viewed_restaurant,
    s.added_item,
    s.started_checkout,
    s.placed_order,

    CASE
        WHEN s.opened_app = 1
            AND s.viewed_restaurant = 1
            AND s.added_item = 1
            AND s.started_checkout = 1
            AND s.placed_order = 1
        THEN 1
        ELSE 0
    END AS has_complete_journey,

    CASE
        WHEN s.promo_code IS NOT NULL THEN 1
        ELSE 0
    END AS has_promotion,

    o.order_status,
    o.subtotal_amount,
    o.discount_amount,
    o.total_amount,
    o.is_delivered,
    o.is_cancelled

FROM {{ ref('int_marketing_sessions') }} s

LEFT JOIN {{ ref('fct_orders') }} o
    ON s.order_id = o.order_id