with orders as (
    select * from {{ ref('stg_shop__orders') }}
)

select order_id, city, amount_eur from orders
