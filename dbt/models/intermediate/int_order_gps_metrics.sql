SELECT
    order_id,

    COUNT(*) AS total_gps_pings,

    ROUND(AVG(speed_kmh), 2) AS avg_speed_kmh,

    MIN(speed_kmh) AS min_speed_kmh,

    MAX(speed_kmh) AS max_speed_kmh,

    COUNT_IF(speed_kmh < 15) AS low_speed_pings,

    ROUND(
        100.0 * COUNT_IF(speed_kmh < 15)
        / NULLIF(COUNT(speed_kmh), 0),
        2
    ) AS low_speed_pct,

    MIN(ping_timestamp) AS first_ping_at,

    MAX(ping_timestamp) AS last_ping_at

FROM {{ ref('stg_driver_gps_pings') }}

WHERE order_id IS NOT NULL

GROUP BY order_id