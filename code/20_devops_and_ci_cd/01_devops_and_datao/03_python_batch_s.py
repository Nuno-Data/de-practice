# DevOps and DataOps Principles: Python: batch size and risk

changes_per_release = [1, 5, 20]
print([round(1 - 0.98 ** n, 2) for n in changes_per_release])

# Output: [0.02, 0.1, 0.33]. With an illustrative 2 percent risk per change, big releases fail more often.
