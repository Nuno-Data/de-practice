select * from {{ ref('stg_orders') }} where total > 0
