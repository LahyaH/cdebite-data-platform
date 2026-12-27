SELECT
    o.order_id,
    o.user_id,
    o.order_date,
    o.promo_code,
    r.city AS order_city,

    c.campaign_promo_id,
    c.campaign_name,
    c.discount_type,
    c.discount_value,
    c.min_order_subtotal,
    c.target_city,
    c.start_date,
    c.end_date,

    o.order_status,
    o.subtotal_amount,
    o.discount_amount,
    o.total_amount,
    o.is_delivered,
    o.is_cancelled,

    p.estimated_contribution_margin,

    CASE
        WHEN c.campaign_promo_id IS NOT NULL
        THEN 1 ELSE 0
    END AS has_matched_campaign,

    CASE
        WHEN o.order_date BETWEEN c.start_date AND c.end_date
        THEN 1 ELSE 0
    END AS is_valid_campaign_date,

    CASE
        WHEN UPPER(c.target_city) = 'ALL'
            OR LOWER(c.target_city) = LOWER(r.city)
        THEN 1 ELSE 0
    END AS is_valid_target_city,

    CASE
        WHEN o.subtotal_amount >= c.min_order_subtotal
        THEN 1 ELSE 0
    END AS meets_minimum_subtotal

FROM {{ ref('fct_orders') }} o

LEFT JOIN {{ ref('stg_marketing_campaigns_promos') }} c
    ON o.promo_code = c.promo_code

LEFT JOIN {{ ref('dim_restaurants') }} r
    ON o.restaurant_id = r.restaurant_id

LEFT JOIN {{ ref('fct_order_profitability') }} p
    ON o.order_id = p.order_id

WHERE o.has_promo = 1