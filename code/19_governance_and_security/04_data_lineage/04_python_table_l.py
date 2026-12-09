# Data Lineage: Python: table lineage from SQL (naive parsing)

import re

sql = "INSERT INTO mart.sales SELECT o.id, c.name FROM stg.orders o JOIN stg.customers c ON o.cid = c.id"
target = re.search(r"INSERT INTO (\S+)", sql).group(1)
sources = re.findall(r"(?:FROM|JOIN) (\S+)", sql)
print(sources, "->", target)

# Output: ['stg.orders', 'stg.customers'] -> mart.sales. Real tools use full SQL parsers.
