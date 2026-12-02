{{ config(materialized='table') }}

select * from {{ ref('customer_versions') }}
where version <= {{ var('version', 1) }}
qualify row_number() over (partition by id order by version desc) = 1
