# API Ingestion: Python: choose a retry delay

def retry_delay(status, attempt, retry_after=None):
    if status == 429 and retry_after is not None:
        return retry_after
    if status == 429 or 500 <= status < 600:
        return min(60, 2 ** attempt)
    return None

print(retry_delay(429, 1, 7), retry_delay(503, 3), retry_delay(400, 1))

# Output: 7 8 None. Add random jitter in real use.
