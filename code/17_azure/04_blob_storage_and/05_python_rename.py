# Blob Storage and ADLS Gen2: Python: rename cost in two namespaces (simulation)

files = 5000
flat_operations = files * 2
hierarchical_operations = 1
print(flat_operations, hierarchical_operations)

# Output: 10000 1. A flat store copies and deletes every object.
