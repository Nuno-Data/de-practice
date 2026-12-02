# Working with APIs: Choose whether and how long to retry

import random

def delay(status, attempt, retry_after=None):
    if status == 429 and retry_after is not None:
        return float(retry_after)
    if status == 429 or 500 <= status < 600:
        return random.uniform(0, min(60, 2 ** attempt))
    return None

print(delay(429, 1, "5"), delay(400, 1), 0 <= delay(503, 3) <= 8)

# Output: 5.0 None True. Retry-After can also be a date.
