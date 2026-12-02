# Operations, Monitoring and Consumer Lag: Python: estimate disk with headroom

replicated_gb, brokers, maximum_usage = 3000, 3, 0.7
print(round(replicated_gb / brokers / maximum_usage))

# Output: 1429 GB per broker before uneven placement and other overhead
