{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}

with available as (
    select * from {{ ref('order_changes') }}
    where version <= {{ var('through_version', 1) }}
), latest as (
    select * from available
    qualify row_number() over (partition by id order by version desc) = 1
)

select * from latest
{% if is_incremental() %}
where version >= (select max(version) from {{ this }})
{% endif %}
