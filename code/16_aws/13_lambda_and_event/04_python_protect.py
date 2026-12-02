# Lambda and EventBridge: Python: protect a database

connections, reserve, per_function = 100, 20, 4
print((connections - reserve) // per_function)

# Output: 20 concurrent functions
