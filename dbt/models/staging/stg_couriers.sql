SELECT
    CAST(courier_id AS STRING) AS courier_id,
    TRIM(full_name) AS full_name,
    TRIM(phone_number) AS phone_number,
    TRIM(city) AS city,
    LOWER(TRIM(vehicle_type)) AS vehicle_type,
    CAST(created_at AS TIMESTAMP) AS created_at,
    _ingested_at,
    _source

FROM {{ source('bronze', 'couriers') }}