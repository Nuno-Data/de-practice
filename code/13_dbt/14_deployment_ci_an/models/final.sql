select id, total * 2 as total from {{ ref('base') }}
