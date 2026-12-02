select c.id, n.country_name
from (values (1, 'PT'), (2, 'XX')) as c(id, code)
left join {{ ref('country_names') }} as n on n.country_code = c.code
