# Installation and Core Workflow: Python: reading a plan summary

actions = ["create", "create", "update", "replace", "delete"]
from collections import Counter
c = Counter(actions)
print(f"Plan: {c['create'] + c['replace']} to add, {c['update']} to change, {c['delete'] + c['replace']} to destroy.")

# Output: Plan: 3 to add, 1 to change, 2 to destroy. A replace counts as both an add and a destroy, so read it carefully.
