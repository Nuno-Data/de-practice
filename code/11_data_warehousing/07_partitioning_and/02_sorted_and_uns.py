# Partitioning and Clustering: Sorted and unsorted blocks

def blocks_read(values, size, wanted):
    blocks = [values[i:i + size] for i in range(0, len(values), size)]
    return sum(min(b) <= wanted <= max(b) for b in blocks), len(blocks)

data = [(i * 37) % 1000 for i in range(1000)]
print(blocks_read(data, 100, 450), blocks_read(sorted(data), 100, 450))

# Output: (10, 10) (1, 10). The same data, sorted, reads one block of ten.
