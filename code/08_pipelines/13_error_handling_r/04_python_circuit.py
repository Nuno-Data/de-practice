# Error Handling, Retries and Dead Letters: Python: circuit breaker

class Breaker:
    def __init__(self, limit):
        self.failures, self.limit = 0, limit

    def call(self, operation):
        if self.failures >= self.limit:
            raise RuntimeError("circuit open")
        try:
            result = operation()
        except TimeoutError:
            self.failures += 1
            raise
        self.failures = 0
        return result

def failing():
    raise TimeoutError

breaker = Breaker(2)
for _ in range(3):
    try:
        breaker.call(failing)
    except Exception as error:
        print(type(error).__name__)

# Output: TimeoutError, TimeoutError, RuntimeError. Production breakers also need a timed recovery state.
