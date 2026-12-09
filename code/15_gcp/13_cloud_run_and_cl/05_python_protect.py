# Cloud Run and Cloud Run functions: Python: protect database capacity

connections, per_instance = 100, 8
print(connections // per_instance)

# Output: 12 maximum instances before reserve and other clients
