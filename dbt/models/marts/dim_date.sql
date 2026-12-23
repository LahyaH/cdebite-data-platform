WITH date_range AS (

    SELECT EXPLODE(
        SEQUENCE(
            MIN(CAST(placed_at AS DATE)),
            MAX(CAST(placed_at AS DATE)),
            INTERVAL 1 DAY
        )
    ) AS date_day

    FROM {{ ref('stg_orders') }}

)

SELECT
    date_day,
    YEAR(date_day) AS year,
    MONTH(date_day) AS month,
    DAY(date_day) AS day,
    QUARTER(date_day) AS quarter,
    DATE_FORMAT(date_day, 'EEEE') AS day_name,
    DATE_FORMAT(date_day, 'MMMM') AS month_name,
    CASE
        WHEN DAYOFWEEK(date_day) IN (1, 7) THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_range