# Partitioning and Clustering: Python: skip clustered blocks

blocks = [(1, 100), (101, 200), (201, 300), (301, 400)]
wanted = (150, 220)
print([block for block in blocks if block[1] >= wanted[0] and block[0] <= wanted[1]])

# Output: [(101, 200), (201, 300)]
