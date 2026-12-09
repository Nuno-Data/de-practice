# Testing and Linting in CI: Mutable default argument bug

def add_row(row, batch=[]):
    batch.append(row)
    return batch

print(add_row(1), add_row(2))

# Output: [1, 2] [1, 2]. The default list is shared between calls, a classic bug that linters report.
