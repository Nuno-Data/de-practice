# Dynamic DAGs and Task Mapping: Python: partial and expand idea

from functools import partial

def process(path, mode):
    return f"{mode}:{path}"

mapped = partial(process, mode="validate")
print(list(map(mapped, ["a", "b"])))

# Output: ['validate:a', 'validate:b']
