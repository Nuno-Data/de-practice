select d.code, coalesce(c.region, 'unmapped') as region
from (values ('01234'), ('55555')) as d(code)
left join {{ ref('codes') }} as c using (code)
