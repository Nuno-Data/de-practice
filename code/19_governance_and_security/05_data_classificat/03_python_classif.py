# Data Classification: Python: classify by column name and sample

import re

rules = [("restricted", re.compile(r"^\d{16}$")), ("confidential", re.compile(r"^[^@\s]+@[^@\s]+$"))]
samples = {"card": ["4111111111111111"], "email": ["ana@example.com"], "city": ["Porto"]}
labels = {}
for col, values in samples.items():
    labels[col] = next((lvl for lvl, rx in rules if all(rx.match(v) for v in values)), "internal")
print(labels)

# Output: {'card': 'restricted', 'email': 'confidential', 'city': 'internal'}
