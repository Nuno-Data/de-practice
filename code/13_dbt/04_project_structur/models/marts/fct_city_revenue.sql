{{ config(materialized='table') }}

select city, sum(total) as revenue
from {{ ref('int_paid_orders') }}
group by city
