# Structured, Semi-Structured and Unstructured Data: Python: extract structure from free text

import re

note = "Customer reports order #1042 arrived late on 2026-01-05."
print(re.search(r"#(\d+)", note).group(1))
print(re.search(r"\d{4}-\d{2}-\d{2}", note).group())

# Output: 1042, then 2026-01-05
