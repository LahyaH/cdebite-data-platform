SELECT
    payment_id,
    order_id,
    payment_method,
    payment_status,
    amount,
    currency,
    attempt_number,

    CAST(created_at AS DATE) AS payment_date,
    created_at,
    updated_at,

    CASE
        WHEN attempt_number > 1 THEN 1
        ELSE 0
    END AS is_retry,

    _ingested_at

FROM {{ ref('stg_payments') }}