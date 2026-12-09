# Data Profiling: Python: value patterns

import re
from collections import Counter

codes = ["PT-1234", "PT-9876", "pt1234", "ES-0001", "1234"]
print(Counter(re.sub(r"[A-Z]", "A", re.sub(r"[a-z]", "a", re.sub(r"\d", "9", c))) for c in codes))

# Output: Counter({'AA-9999': 3, 'aa9999': 1, '9999': 1})
