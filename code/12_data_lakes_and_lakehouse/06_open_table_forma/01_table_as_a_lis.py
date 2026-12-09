# Open Table Formats Overview: Table as a list of files

log = [{"add": ["a", "b"]}, {"add": ["c"], "remove": ["a"]}, {"add": ["d"], "remove": ["b", "c"]}]

def files_at(version):
    live = set()
    for commit in log[:version + 1]:
        live -= set(commit.get("remove", []))
        live |= set(commit.get("add", []))
    return sorted(live)

print([files_at(v) for v in range(3)])

# Output: [['a', 'b'], ['b', 'c'], ['d']]
