SELECT
    CAST(order_item_id AS STRING) AS order_item_id,
    CAST(order_id AS STRING) AS order_id,
    TRIM(item_name) AS item_name,
    LOWER(TRIM(item_category)) AS item_category,
    CAST(quantity AS INT) AS quantity,
    CAST(unit_price AS DECIMAL(18,2)) AS unit_price,
    CAST(line_total AS DECIMAL(18,2)) AS line_total,
    CAST(created_at AS TIMESTAMP) AS created_at,
    _ingested_at,
    _source

FROM {{ source('bronze', 'order_items') }}