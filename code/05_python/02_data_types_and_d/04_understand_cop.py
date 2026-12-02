# Data Types and Data Structures: Understand copies

from copy import deepcopy

original = {"tags": ["new"]}
shallow = original.copy()
independent = deepcopy(original)
original["tags"].append("paid")
print(shallow, independent)

# Output: {'tags': ['new', 'paid']} {'tags': ['new']}
