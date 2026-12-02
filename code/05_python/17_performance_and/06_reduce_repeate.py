# Performance and Memory Profiling: Reduce repeated text memory

import pandas as pd

text = pd.Series(["Porto", "Lisbon"] * 10_000, dtype="string")
category = text.astype("category")
print(category.memory_usage(deep=True) < text.memory_usage(deep=True))

# Output: True
