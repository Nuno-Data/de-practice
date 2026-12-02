{{ config(tags=['reporting']) }}

select id + 1 as id from {{ ref('b') }}
