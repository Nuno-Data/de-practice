select f.order_date, c.country, count(*) as orders, sum(f.amount) as revenue
from {{ ref('fct_orders') }} f
join {{ ref('dim_customers') }} c using (customer_id)
group by 1, 2
