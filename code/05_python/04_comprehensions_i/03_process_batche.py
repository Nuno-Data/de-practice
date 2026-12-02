# Comprehensions, Iterators and Generators: Process batches

from itertools import islice

def batches(items, size):
    iterator = iter(items)
    while batch := list(islice(iterator, size)):
        yield batch

print(list(batches(range(7), 3)))

# Output: [[0, 1, 2], [3, 4, 5], [6]]
