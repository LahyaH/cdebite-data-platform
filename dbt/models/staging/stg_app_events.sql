SELECT
    CAST(event_id AS STRING) AS event_id,
    CAST(session_id AS STRING) AS session_id,
    CAST(user_id AS STRING) AS user_id,
    CAST(order_id AS STRING) AS order_id,
    CAST(restaurant_id AS STRING) AS restaurant_id,
    LOWER(TRIM(event_name)) AS event_name,
    CAST(event_timestamp AS TIMESTAMP) AS event_timestamp,
    CAST(ingested_at AS TIMESTAMP) AS ingested_at,
    UPPER(TRIM(promo_code)) AS promo_code,
    LOWER(TRIM(device_platform)) AS device_platform,
    TRIM(app_version) AS app_version,
    TRIM(city) AS city,
    event_properties,
    CAST(year AS INT) AS year,
    CAST(month AS INT) AS month,
    CAST(day AS INT) AS day,
    _ingested_at,
    _source

FROM {{ source('bronze', 'app_events') }}