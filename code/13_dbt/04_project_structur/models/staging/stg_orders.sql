select
    cast("ID" as integer) as order_id,
    lower(trim("City")) as city,
    cast("Total" as decimal(10, 2)) as total
from {{ ref('raw_orders') }}
