# Workspaces, Notebooks and Git Folders: Python: detect hidden cell-order dependencies (simulation)

cells = [("print_total", {"total"}, set()), ("load_total", set(), {"total"})]
available, missing = set(), []
for name, needs, creates in cells:
    if needs - available:
        missing.append((name, sorted(needs - available)))
    available |= creates
print(missing)

# Output: print_total runs before total exists.
