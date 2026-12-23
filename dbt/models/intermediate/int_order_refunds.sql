SELECT
    order_id,

    COUNT(*) AS total_support_tickets,

    SUM(
        CASE
            WHEN status = 'approved' THEN refund_amount
            ELSE 0
        END
    ) AS approved_refund_amount,

    SUM(
        CASE
            WHEN status = 'pending' THEN refund_amount
            ELSE 0
        END
    ) AS pending_refund_amount,

    COUNT_IF(status = 'approved') AS approved_refund_count,

    COUNT_IF(status = 'pending') AS pending_refund_count

FROM {{ ref('stg_support_refunds_disputes') }}

GROUP BY order_id