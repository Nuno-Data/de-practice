# Replication and Durability: Python: decide whether a write is accepted

def accepted(isr, minimum, acks):
    if acks == "all":
        return isr >= minimum
    return isr >= 1

print(accepted(3, 2, "all"), accepted(1, 2, "all"), accepted(1, 2, "1"))

# Output: True False True
