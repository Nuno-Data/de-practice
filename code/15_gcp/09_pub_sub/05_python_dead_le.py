# Pub/Sub: Python: dead-letter decision (simulation)

def route(attempts, maximum=5):
    return "dead-letter" if attempts >= maximum else "retry"

print(route(4), route(5))

# Output: retry dead-letter
