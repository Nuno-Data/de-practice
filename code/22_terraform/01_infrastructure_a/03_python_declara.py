# Infrastructure as Code Basics: Python: declarative means desired state, not steps

desired = {"bucket:raw", "bucket:curated", "dataset:analytics"}
actual = {"bucket:raw", "bucket:tmp-old"}
print("create", sorted(desired - actual))
print("delete", sorted(actual - desired))

# Output: create ['bucket:curated', 'dataset:analytics'], then delete ['bucket:tmp-old']. The tool computes the steps from the difference.
