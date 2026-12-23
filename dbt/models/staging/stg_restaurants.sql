SELECT
    CAST(restaurant_id AS STRING) AS restaurant_id,
    TRIM(restaurant_name) AS restaurant_name,
    LOWER(TRIM(cuisine_type)) AS cuisine_type,
    TRIM(city) AS city,
    TRIM(street_address) AS street_address,
    CAST(latitude AS DOUBLE) AS latitude,
    CAST(longitude AS DOUBLE) AS longitude,
    CAST(avg_prep_time_mins AS DOUBLE) AS avg_prep_time_mins,
    CAST(is_active AS BOOLEAN) AS is_active,
    CAST(created_at AS TIMESTAMP) AS created_at,
    CAST(updated_at AS TIMESTAMP) AS updated_at,
    _ingested_at,
    _source

FROM {{ source('bronze', 'restaurants') }}