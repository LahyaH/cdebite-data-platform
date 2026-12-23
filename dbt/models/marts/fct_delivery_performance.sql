SELECT
    o.order_id,
    o.user_id,
    o.restaurant_id,
    o.courier_id,
    o.order_date,

    r.city,
    c.vehicle_type,

    o.placed_at,
    o.preparing_at,
    o.picked_up_at,
    o.delivered_at,

    o.preparation_minutes,
    o.transit_minutes,
    o.total_delivery_minutes,

    r.avg_prep_time_mins AS expected_prep_minutes,

    o.preparation_minutes - r.avg_prep_time_mins
        AS preparation_delay_minutes,

    HOUR(o.placed_at) AS order_hour,

    CASE
        WHEN o.total_delivery_minutes > 60 THEN 1
        ELSE 0
    END AS is_delayed,

    g.total_gps_pings,
    g.avg_speed_kmh,
    g.min_speed_kmh,
    g.max_speed_kmh,
    g.low_speed_pings,
    g.low_speed_pct,

    CASE
        WHEN g.order_id IS NOT NULL THEN 1
        ELSE 0
    END AS has_gps_data,

    cc.shift_id,

    CASE
        WHEN cc.shift_id IS NOT NULL THEN 1
        ELSE 0
    END AS has_matched_shift,

    cc.cost_method AS courier_cost_method

FROM {{ ref('fct_orders') }} o

LEFT JOIN {{ ref('dim_restaurants') }} r
    ON o.restaurant_id = r.restaurant_id

LEFT JOIN {{ ref('dim_couriers') }} c
    ON o.courier_id = c.courier_id

LEFT JOIN {{ ref('int_order_gps_metrics') }} g
    ON o.order_id = g.order_id

LEFT JOIN {{ ref('int_courier_costs') }} cc
    ON o.order_id = cc.order_id

WHERE o.is_delivered = 1