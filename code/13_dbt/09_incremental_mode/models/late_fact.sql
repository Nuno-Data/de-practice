{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}
with src as (
    select * from (values
        (1, date '2026-01-01', 1), (2, date '2026-01-03', 1), (3, date '2026-01-02', 2)
    ) as t(id, day, arrived_in_run)
    where arrived_in_run <= {{ var('run', 1) }}
)

select id, day from src
{% if is_incremental() %}
where day >= (select max(day) from {{ this }}) - interval {{ var('lookback', 0) }} day
{% endif %}
