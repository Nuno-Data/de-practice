# Secrets Management: Python: a simple secret scan

import re

code = 'db = connect(user="app", password="hunter2")\nkey = "AKIA1234567890ABCDEF"\nname = "orders"'
patterns = {"password": r"password\s*=\s*\"[^\"]+\"", "aws_key_id": r"AKIA[0-9A-Z]{16}"}
print([n for n, p in patterns.items() if re.search(p, code)])

# Output: ['password', 'aws_key_id']
