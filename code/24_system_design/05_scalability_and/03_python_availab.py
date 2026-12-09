# Scalability and Reliability: Python: availability of components in a chain

components = {"source db": 0.999, "ingestion": 0.995, "warehouse": 0.999, "orchestrator": 0.99}
total = 1.0
for a in components.values():
    total *= a
print(round(total * 100, 2), round((1 - total) * 365, 1))

# Output: 98.31 6.2. Chained dependencies multiply: about six bad days a year unless runs retry and catch up.
