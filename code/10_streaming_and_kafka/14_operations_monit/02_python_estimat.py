# Operations, Monitoring and Consumer Lag: Python: estimate catch-up time

backlog, arrival_rate, processing_rate = 60_000, 100, 300
print(backlog / (processing_rate - arrival_rate))

# Output: 300.0 seconds if rates remain stable
