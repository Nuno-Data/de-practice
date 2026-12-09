# Why Data Quality Matters: Python: cost of an error by stage (illustrative)

stages = ["source", "pipeline", "warehouse", "dashboard", "decision"]
print({stage: 10 ** i for i, stage in enumerate(stages)})

# Output: 1, 10, 100, 1000 and 10000 units. An illustrative rule of thumb, not a measured law.
