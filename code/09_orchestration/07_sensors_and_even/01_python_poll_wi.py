# Sensors and Event-Driven Triggers: Python: poll with a timeout

def wait_for(check, times, timeout):
    for elapsed in times:
        if elapsed > timeout:
            return "timeout"
        if check(elapsed):
            return "ready"
    return "timeout"

print(wait_for(lambda t: t >= 20, [0, 10, 20, 30], timeout=25))
print(wait_for(lambda t: t >= 40, [0, 10, 20, 30], timeout=25))

# Output: ready, then timeout
