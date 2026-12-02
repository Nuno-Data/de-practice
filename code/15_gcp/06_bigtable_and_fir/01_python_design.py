# Bigtable and Firestore: Python: design a Bigtable-style time key

def row_key(device, timestamp):
    return f"{device}#{9_999_999_999 - timestamp:010d}"

keys = sorted([row_key("d1", 100), row_key("d1", 200), row_key("d2", 150)])
print(keys[0] == row_key("d1", 200))

# Output: True. The newest event for d1 sorts first.
