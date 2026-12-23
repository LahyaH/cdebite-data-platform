SELECT
    user_id,
    city,
    CAST(signup_at AS DATE) AS signup_date,
    account_status

FROM {{ ref('stg_users') }}