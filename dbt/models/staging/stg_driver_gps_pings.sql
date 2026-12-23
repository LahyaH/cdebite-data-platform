WITH cleaned AS (

    SELECT
        CAST(ping_id AS STRING) AS ping_id,
        CAST(courier_id AS STRING) AS courier_id,
        CAST(order_id AS STRING) AS order_id,
        CAST(ping_timestamp AS TIMESTAMP) AS ping_timestamp,
        CAST(received_at AS TIMESTAMP) AS received_at,
        CAST(latitude AS DOUBLE) AS latitude,
        CAST(longitude AS DOUBLE) AS longitude,
        CAST(speed_kmh AS DOUBLE) AS speed_kmh,
        CAST(heading_deg AS DOUBLE) AS heading_deg,
        CAST(accuracy_m AS DOUBLE) AS accuracy_m,
        LOWER(TRIM(courier_status)) AS courier_status,
        CAST(battery_pct AS DOUBLE) AS battery_pct,
        CAST(year AS INT) AS year,
        CAST(month AS INT) AS month,
        CAST(day AS INT) AS day,
        _ingested_at,
        _source

    FROM {{ source('bronze', 'driver_gps_pings') }}

)

SELECT *
FROM cleaned

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY ping_id
    ORDER BY received_at DESC, _ingested_at DESC
) = 1