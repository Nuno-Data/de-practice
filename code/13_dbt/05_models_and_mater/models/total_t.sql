{{ config(materialized='table') }}
select id, amount * 2 as amount from {{ ref('base_v') }}
