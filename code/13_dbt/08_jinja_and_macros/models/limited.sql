select * from range({{ var('row_limit', 3) }}) as numbers(id)
