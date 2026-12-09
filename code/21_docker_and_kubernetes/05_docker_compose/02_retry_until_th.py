# Docker Compose: Retry until the dependency is ready

ready_after = 3
attempts = 0
while True:
    attempts += 1
    if attempts >= ready_after:
        print("connected after", attempts, "attempts")
        break
    wait = min(2 ** attempts, 30)

# Output: connected after 3 attempts. Applications should retry with backoff even when Compose orders startup.
