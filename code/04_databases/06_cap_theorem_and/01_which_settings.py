# CAP Theorem and Consistency Models: Which settings overlap?

def overlap(n, w, r):
    return r + w > n

print([(w, r, overlap(3, w, r)) for w, r in [(1, 1), (2, 2), (3, 1), (1, 2)]])

# Output: [(1, 1, False), (2, 2, True), (3, 1, True), (1, 2, False)]
