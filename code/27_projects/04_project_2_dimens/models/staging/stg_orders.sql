select
    id as order_id,
    customer_id,
    cast(ordered_at as date) as order_date,
    lower(status) as status,
    cast(amount as decimal(12, 2)) as amount
from {{ ref('raw_orders') }}
