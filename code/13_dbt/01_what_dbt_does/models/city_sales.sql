select city, sum(total) as revenue
from {{ ref('raw_orders') }}
group by city
