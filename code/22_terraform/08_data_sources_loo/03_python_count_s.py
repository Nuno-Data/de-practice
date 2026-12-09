# Data Sources, Loops and Conditionals: Python: count shifts, for_each does not

before = ["raw", "staging", "marts"]
after = ["raw", "marts"]
count_changes = [f"[{i}] {b} -> {a}" for i, (b, a) in enumerate(zip(before, after)) if a != b] + [f"[{len(after)}] destroy"]
each_changes = [f'["{k}"] destroy' for k in set(before) - set(after)]
print(count_changes, each_changes)

# Output: ['[1] staging -> marts', '[2] destroy'] ['["staging"] destroy']. With count, the marts resource is rewritten in place of staging and index 2 is destroyed; with for_each only staging goes.
