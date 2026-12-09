# Environments and Package Management: Two versions cannot live together

def compatible(requirements, candidates):
    return [v for v in candidates if all(low <= v < high for low, high in requirements)]

print(compatible([(1, 3), (2, 4)], [1, 2, 3]))
print(compatible([(1, 2), (2, 4)], [1, 2, 3]))

# Output: [2], then []. The second set of requirements has no solution, however often you reinstall.
