SELECT
    courier_id,
    city,
    vehicle_type,
    CAST(created_at AS DATE) AS registration_date

FROM {{ ref('stg_couriers') }}