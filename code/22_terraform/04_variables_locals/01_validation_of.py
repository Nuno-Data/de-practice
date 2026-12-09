# Variables, Locals and Outputs: Validation of names

import re

rules = {"bucket": r"^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", "dataset": r"^[A-Za-z0-9_]{1,1024}$"}
tests = [("bucket", "acme-lake-raw-prod"), ("bucket", "Acme_Lake"), ("dataset", "sales_marts"), ("dataset", "sales-marts")]
print([(kind, name, bool(re.match(rules[kind], name))) for kind, name in tests])

# Output: acme-lake-raw-prod True, Acme_Lake False, sales_marts True, sales-marts False. A validation block catches these at plan time instead of failing during apply. Simplified rules.
