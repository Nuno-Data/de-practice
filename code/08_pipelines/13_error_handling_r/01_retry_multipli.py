# Error Handling, Retries and Dead Letters: Retry multiplication and thresholds

layers, attempts = 3, 3
print(attempts ** layers, round(0.1 ** 3, 4))

def decide(failed, total, limit=0.02):
    return "stop" if failed / total > limit else "quarantine"

print(decide(5, 1000), decide(1000, 1000))

# Output: 27 0.001, then quarantine stop
