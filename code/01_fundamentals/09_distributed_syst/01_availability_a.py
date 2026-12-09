# Distributed Systems Basics: Availability and quorum

chain = 0.999 ** 5
print(round(chain, 4), round((1 - chain) * 8760), round((1 - 0.999) * 8760))

def tolerates(nodes):
    return (nodes - 1) // 2

print([tolerates(n) for n in (3, 4, 5)])

# Output: 0.995 44 9, then [1, 1, 2]
