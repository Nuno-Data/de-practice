{% set statuses = ['paid', 'cancelled'] %}
with o as (
    select * from (values (1, 'paid', 1050), (2, 'cancelled', 300), (3, 'paid', 950)) as t(id, status, cents)
)

select
    count(*) as orders
    {%- for s in statuses %},
    sum(case when status = '{{ s }}' then {{ cents_to_eur('cents') }} else 0 end) as {{ s }}_eur
    {%- endfor %}
from o
