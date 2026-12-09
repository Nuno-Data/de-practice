# API Ingestion: Python: a simple rate limiter

class Limiter:
    def __init__(self, interval):
        self.interval, self.next_time = interval, 0.0

    def wait(self, now):
        delay = max(0.0, self.next_time - now)
        self.next_time = now + delay + self.interval
        return delay

limiter = Limiter(0.5)
print([limiter.wait(now) for now in [0.0, 0.1, 0.2]])

# Output: [0.0, 0.4, 0.8]
