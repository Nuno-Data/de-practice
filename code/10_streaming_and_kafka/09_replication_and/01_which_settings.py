# Replication and Durability: Which settings survive?

def can_write(factor, minimum, failed):
    return factor - failed >= minimum

print([[can_write(3, m, f) for f in (0, 1, 2)] for m in (1, 2, 3)])

# Output: [[True, True, True], [True, True, False], [True, False, False]]
