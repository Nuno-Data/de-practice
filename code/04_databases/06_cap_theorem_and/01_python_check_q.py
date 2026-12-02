# CAP Theorem and Consistency Models: Python: check quorum overlap

def overlaps(n, r, w):
    return r + w > n

print(overlaps(3, 2, 2), overlaps(3, 1, 1))

# Output: True False
