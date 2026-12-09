# Official Documentation: Python: the standard library documents itself

import itertools, inspect

doc = inspect.getdoc(itertools.groupby)
print(doc.splitlines()[0])
print([(k, len(list(g))) for k, g in itertools.groupby("aaabccdd")])

# Output: make an iterator that returns consecutive keys and groups from the iterable. Then [('a', 3), ('b', 1), ('c', 2), ('d', 2)]. help() and inspect.getdoc show the official docstring offline; note that groupby only groups consecutive equal keys, so sort first.
