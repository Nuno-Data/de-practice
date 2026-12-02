# Producers: Python: form batches

from itertools import batched

messages = [f"m{number}" for number in range(7)]
print([len(batch) for batch in batched(messages, 3)])

# Output: [3, 3, 1]
