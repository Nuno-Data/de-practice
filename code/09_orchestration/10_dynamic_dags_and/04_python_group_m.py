# Dynamic DAGs and Task Mapping: Python: group many files into batches

from itertools import batched

files = [f"part-{n}" for n in range(7)]
print([list(batch) for batch in batched(files, 3)])

# Output: three batches with 3, 3 and 1 files
