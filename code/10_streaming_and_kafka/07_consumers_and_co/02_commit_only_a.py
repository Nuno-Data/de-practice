# Consumers and Consumer Groups: Commit only a continuous range

def next_commit(position, done):
    while position in done:
        position += 1
    return position

print(next_commit(10, {10, 11, 13, 14}), next_commit(10, {11, 12}))

# Output: 12 10. Offset 12 is not finished, so 13 and 14 cannot be committed yet.
