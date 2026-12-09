# CI-CD for Data Pipelines and Schema Changes: Plan the migration of a rename

steps = ["add column email", "backfill email from mail", "write both columns", "move readers to email", "stop writing mail", "drop mail"]
releases = [steps[:3], steps[3:4], steps[4:]]
for i, r in enumerate(releases, 1):
    print(i, r)

# Output: release 1 adds, backfills and dual-writes, release 2 moves readers, release 3 stops writing and drops. Each release can be rolled back alone.
