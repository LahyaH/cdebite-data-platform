SELECT
    o.order_id,
    o.restaurant_id,
    o.order_date,
    o.subtotal_amount,
    c.contract_id,
    c.commission_pct,
    c.effective_from,
    c.effective_to,

    ROUND(
        o.subtotal_amount * (c.commission_pct / 100.0),
        2
    ) AS commission_revenue

FROM {{ ref('fct_orders') }} o

LEFT JOIN {{ ref('stg_restaurant_commission_contracts') }} c
    ON o.restaurant_id = c.restaurant_id
    AND o.order_date BETWEEN c.effective_from
                         AND c.effective_to

WHERE o.is_delivered = 1