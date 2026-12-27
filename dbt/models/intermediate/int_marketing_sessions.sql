SELECT
    session_id,

    MAX(user_id) AS user_id,
    MAX(city) AS city,
    MAX(device_platform) AS device_platform,
    MAX(NULLIF(promo_code, '')) AS promo_code,
    MAX(order_id) AS order_id,

    CAST(MIN(event_timestamp) AS DATE) AS session_date,

    MIN(event_timestamp) AS session_start_at,
    MAX(event_timestamp) AS session_end_at,

    COUNT(*) AS total_events,

    MAX(CASE WHEN event_name = 'app_opened'
        THEN 1 ELSE 0 END) AS opened_app,

    MAX(CASE WHEN event_name = 'restaurant_viewed'
        THEN 1 ELSE 0 END) AS viewed_restaurant,

    MAX(CASE WHEN event_name = 'item_added'
        THEN 1 ELSE 0 END) AS added_item,

    MAX(CASE WHEN event_name = 'checkout_started'
        THEN 1 ELSE 0 END) AS started_checkout,

    MAX(CASE WHEN event_name = 'order_placed'
        THEN 1 ELSE 0 END) AS placed_order,

    TIMESTAMPDIFF(
        SECOND,
        MIN(event_timestamp),
        MAX(event_timestamp)
    ) AS session_duration_seconds

FROM {{ ref('stg_app_events') }}

GROUP BY session_id