WITH courier_rates AS (

    SELECT
        courier_id,
        AVG(base_hourly_rate) AS avg_hourly_rate

    FROM {{ ref('stg_courier_shifts_incentives') }}

    GROUP BY courier_id

)

SELECT
    o.order_id,
    o.courier_id,
    o.transit_minutes,
    s.shift_id,

    COALESCE(
        s.base_hourly_rate,
        r.avg_hourly_rate
    ) AS hourly_rate,

    ROUND(
        (o.transit_minutes / 60.0) *
        COALESCE(s.base_hourly_rate, r.avg_hourly_rate),
        2
    ) AS estimated_courier_cost,

    CASE
        WHEN s.base_hourly_rate IS NOT NULL
            THEN 'matched_shift'
        WHEN r.avg_hourly_rate IS NOT NULL
            THEN 'estimated_rate'
        ELSE 'missing_rate'
    END AS cost_method

FROM {{ ref('fct_orders') }} o

LEFT JOIN {{ ref('stg_courier_shifts_incentives') }} s
    ON o.courier_id = s.courier_id
    AND o.picked_up_at >= s.shift_start_ts
    AND o.picked_up_at < s.shift_end_ts

LEFT JOIN courier_rates r
    ON o.courier_id = r.courier_id

WHERE o.is_delivered = 1