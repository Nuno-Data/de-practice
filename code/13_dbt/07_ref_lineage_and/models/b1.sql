{{ config(tags=['finance']) }}
select id from {{ ref('a1') }}
