# Functions, Arguments and Scope: Make options keyword-only

def load(rows, *, dry_run=False, batch_size=100):
    return f"{len(rows)} rows, dry_run={dry_run}, batch={batch_size}"

print(load([1, 2], dry_run=True))

# Output: 2 rows, dry_run=True, batch=100
