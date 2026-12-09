# Benchmarking and Load Testing: Throughput where latency breaks

service_ms = 50
workers = 8
capacity = workers * 1000 / service_ms
for load in (80, 140, 155):
    util = load / capacity
    print(load, round(util, 2), round(service_ms / (1 - util)))

# Output: 80 0.5 100 / 140 0.88 400 / 155 0.97 1600. A simple queueing approximation: at 50 percent utilization latency doubles, near 97 percent it is 32 times the service time. Plan headroom, not 100 percent use.
