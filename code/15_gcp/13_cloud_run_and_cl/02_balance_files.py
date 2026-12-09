# Cloud Run and Cloud Run functions: Balance files between tasks

files = [900, 800, 300, 200, 200, 100]
by_index = [sum(files[i::2]) for i in range(2)]
balanced = [0, 0]
for size in sorted(files, reverse=True):
    balanced[balanced.index(min(balanced))] += size
print(by_index, balanced)

# Output: [1400, 1100] [1300, 1200]
