select i as id, date '2026-01-01' + cast(i as integer) as day
from range(10) as t(i)
{% if target.name == 'dev' %}
where i < 3
{% endif %}
