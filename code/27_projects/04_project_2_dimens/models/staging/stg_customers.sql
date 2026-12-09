select id as customer_id, name, upper(country) as country, cast(created_at as date) as created_date
from {{ ref('raw_customers') }}
