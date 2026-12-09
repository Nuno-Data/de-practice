# Blob Storage and ADLS Gen2: Python: tier by last access

def tier(days):
    return "archive" if days >= 180 else "cold" if days >= 90 else "cool" if days >= 30 else "hot"

print([tier(d) for d in (3, 45, 100, 400)])

# Output: ['hot', 'cool', 'cold', 'archive']
