# Azure Functions and Logic Apps: Python: retry delays

print([min(60, 2 ** attempt) for attempt in range(1, 8)])

# Output: [2, 4, 8, 16, 32, 60, 60]
