SELECT
    order_id,

    COUNT(*) AS total_payment_attempts,

    COUNT_IF(payment_status = 'succeeded')
        AS successful_attempts,

    COUNT_IF(payment_status = 'failed')
        AS failed_attempts,

    SUM(is_retry) AS total_retries,

    SUM(
        CASE
            WHEN payment_status = 'succeeded' THEN amount
            ELSE 0
        END
    ) AS successful_payment_amount,

    SUM(
        CASE
            WHEN payment_status = 'failed' THEN amount
            ELSE 0
        END
    ) AS failed_payment_amount,

    MAX(
        CASE
            WHEN payment_status = 'succeeded' THEN 1
            ELSE 0
        END
    ) AS is_paid

FROM {{ ref('fct_payments') }}

GROUP BY order_id