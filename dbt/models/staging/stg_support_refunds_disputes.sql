SELECT
    TRIM(ticket_id) AS ticket_id,
    TRIM(order_id) AS order_id,
    LOWER(TRIM(reason)) AS reason,
    TRY_CAST(refund_amount AS DECIMAL(18,2)) AS refund_amount,
    LOWER(TRIM(status)) AS status,
    TRY_CAST(created_at AS TIMESTAMP) AS created_at,
    _ingested_at,
    _source

FROM {{ source('bronze', 'support_refunds_disputes') }}