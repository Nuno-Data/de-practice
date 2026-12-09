# Error Handling, Retries and Dead Letters: Python: dead-letter after allowed attempts

messages = [{"id": 1, "value": "10", "attempts": 0}, {"id": 2, "value": "bad", "attempts": 0}]
results, dead_letters = [], []
while messages:
    message = messages.pop(0)
    try:
        results.append(int(message["value"]))
    except ValueError as error:
        message["attempts"] += 1
        message["reason"] = type(error).__name__
        (messages if message["attempts"] < 3 else dead_letters).append(message)
print(results, dead_letters)

# Output: [10], and message 2 with 3 attempts and ValueError. Known invalid data can go straight to quarantine.
