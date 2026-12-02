{% set statuses = ['paid', 'new'] %}

select
    {{ clean_text("' PORTO '") }} as city
    {% for status in statuses %}
    , sum(case when status = '{{ status }}' then 1 else 0 end) as {{ status }}_count
    {% endfor %}
from (values ('paid'), ('paid'), ('new')) as orders(status)
