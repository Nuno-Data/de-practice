# Scalability and Reliability: Python: retries with exponential backoff and jitter

import random

random.seed(1)
delays = [round(min(60, 2 ** attempt) * random.uniform(0.5, 1.0), 1) for attempt in range(1, 6)]
print(delays)

# Output: [1.1, 3.7, 7.1, 10.0, 23.9]. The ceilings grow as 2, 4, 8, 16, 32 seconds, and each delay is shortened randomly so clients do not retry at the same moment.
