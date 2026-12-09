select
    cast(order_no as integer) as order_id,
    lower(trim(city_name)) as city,
    amt_cents / 100.0 as amount_eur
from {{ ref('raw_shop') }}
