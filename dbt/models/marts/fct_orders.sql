SELECT
    order_id,
    user_id,
    restaurant_id,
    courier_id,
    CAST(placed_at AS DATE) AS order_date,
    promo_code,
    order_status,

    -- Financial measures
    subtotal_amount,
    delivery_fee,
    discount_amount,
    total_amount,

    -- Order timestamps
    placed_at,
    preparing_at,
    picked_up_at,
    delivered_at,
    cancelled_at,

    -- Delivery performance measures
    TIMESTAMPDIFF(
        MINUTE, preparing_at, picked_up_at
    ) AS preparation_minutes,

    TIMESTAMPDIFF(
        MINUTE, picked_up_at, delivered_at
    ) AS transit_minutes,

    TIMESTAMPDIFF(
        MINUTE, placed_at, delivered_at
    ) AS total_delivery_minutes,

    -- Order indicators
    CASE
        WHEN order_status = 'delivered' THEN 1
        ELSE 0
    END AS is_delivered,

    CASE
        WHEN order_status = 'cancelled' THEN 1
        ELSE 0
    END AS is_cancelled,

    CASE
        WHEN promo_code IS NOT NULL
            AND promo_code != '' THEN 1
        ELSE 0
    END AS has_promo,

    _ingested_at

FROM {{ ref('stg_orders') }}