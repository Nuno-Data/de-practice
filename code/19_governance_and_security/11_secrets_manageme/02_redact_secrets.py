# Secrets Management: Redact secrets before logging

import re

line = "connecting with postgresql://etl:S3cret!@db:5432/sales token=abc123"
print(re.sub(r"(://[^:]+:)[^@]+@", r"\1****@", re.sub(r"token=\S+", "token=****", line)))

# Output: connecting with postgresql://etl:@db:5432/sales token=
