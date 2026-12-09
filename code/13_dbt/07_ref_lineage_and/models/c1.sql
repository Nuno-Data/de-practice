{{ config(tags=['finance']) }}
select b1.id from {{ ref('b1') }} as b1 join {{ ref('b2') }} as b2 using (id)
