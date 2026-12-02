# MWAA and Step Functions: Python: bounded map batches

from itertools import batched

print([len(batch) for batch in batched(range(10), 4)])

# Output: [4, 4, 2]
