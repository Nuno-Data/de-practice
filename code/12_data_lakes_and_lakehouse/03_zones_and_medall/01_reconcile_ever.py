# Zones and Medallion Architecture: Reconcile every row

received = [(1, 10), (1, 10), (2, None), (3, 7), (None, 5)]
seen, accepted, quarantine, duplicates = set(), [], [], 0
for key, amount in received:
    if key is None or amount is None:
        quarantine.append((key, amount))
    elif key in seen:
        duplicates += 1
    else:
        seen.add(key)
        accepted.append((key, amount))
print(len(accepted), len(quarantine), duplicates, len(received) == len(accepted) + len(quarantine) + duplicates)

# Output: 2 2 1 True
