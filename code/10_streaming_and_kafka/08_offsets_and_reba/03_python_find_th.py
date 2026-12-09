# Offsets and Rebalancing: Python: find the safe commit

committed, completed = 10, {10, 11, 13}
while committed in completed:
    committed += 1
print(committed)

# Output: 12. Offset 13 is complete, but 12 is still missing.
