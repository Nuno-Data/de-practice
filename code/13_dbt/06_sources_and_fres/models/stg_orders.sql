select id as order_id, total from {{ source('shop', 'orders') }}
