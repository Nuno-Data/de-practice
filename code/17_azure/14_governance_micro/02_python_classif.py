# Governance: Microsoft Purview: Python: classify columns by pattern

import re

samples = {"contact": ["ana@example.com", "rui@example.com"], "city": ["Porto", "Lisboa"]}
pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]+$")
print({c: sum(bool(pattern.match(v)) for v in vals) / len(vals) >= 0.6 for c, vals in samples.items()})

# Output: {'contact': True, 'city': False}
