# Open Table Formats Overview: Python: a tiny table log

commits = [{"add": ["a.parquet"]}, {"add": ["b.parquet"]}, {"add": ["c.parquet"], "remove": ["a.parquet"]}]

def files(version):
    active = set()
    for commit in commits[:version + 1]:
        active |= set(commit.get("add", []))
        active -= set(commit.get("remove", []))
    return sorted(active)

print(files(0), files(2))

# Output: ['a.parquet'] ['b.parquet', 'c.parquet']
