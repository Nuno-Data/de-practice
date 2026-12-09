{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}
select id, version from {{ ref('changes') }}
{% if is_incremental() %}
where version > (select max(version) from {{ this }})
{% endif %}
