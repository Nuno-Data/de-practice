select id, status, case when status = 'paid' then total else 0 end as net_total
from {{ ref('raw_orders') }}
