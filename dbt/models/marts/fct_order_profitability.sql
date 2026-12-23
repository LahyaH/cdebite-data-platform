WITH order_financials AS (

    SELECT
        o.order_id,
        o.user_id,
        o.restaurant_id,
        o.courier_id,
        o.order_date,
        o.order_status,
        o.promo_code,
        o.is_delivered,
        o.subtotal_amount,
        o.delivery_fee,
        o.discount_amount,
        o.total_amount,

        COALESCE(p.is_paid, 0) AS is_paid,
        COALESCE(p.total_payment_attempts, 0)
            AS total_payment_attempts,
        COALESCE(p.total_retries, 0) AS total_retries,
        COALESCE(p.successful_payment_amount, 0)
            AS successful_payment_amount,

        c.commission_pct,
        c.commission_revenue,

        cc.estimated_courier_cost,
        cc.cost_method AS courier_cost_method,

        COALESCE(r.approved_refund_amount, 0)
            AS approved_refund_amount,

        COALESCE(r.pending_refund_amount, 0)
            AS pending_refund_amount

    FROM {{ ref('fct_orders') }} o

    LEFT JOIN {{ ref('int_order_payments') }} p
        ON o.order_id = p.order_id

    LEFT JOIN {{ ref('int_restaurant_commissions') }} c
        ON o.order_id = c.order_id

    LEFT JOIN {{ ref('int_courier_costs') }} cc
        ON o.order_id = cc.order_id

    LEFT JOIN {{ ref('int_order_refunds') }} r
        ON o.order_id = r.order_id

)

SELECT
    *,

    CASE
        WHEN is_delivered = 1 AND is_paid = 1
        THEN ROUND(
            commission_revenue + delivery_fee,
            2
        )
    END AS estimated_platform_revenue,

    CASE
        WHEN is_delivered = 1 AND is_paid = 1
        THEN ROUND(
            commission_revenue
            + delivery_fee
            - discount_amount
            - estimated_courier_cost
            - approved_refund_amount,
            2
        )
    END AS estimated_contribution_margin

FROM order_financials