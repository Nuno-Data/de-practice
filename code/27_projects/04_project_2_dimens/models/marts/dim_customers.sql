select customer_id, name, country, created_date
from {{ ref('stg_customers') }}
