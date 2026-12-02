# Kafka Connect: Python: a small record transformation

record = {"id": 1, "email": "ana@example.com", "city": "Porto"}
clean = {key: value for key, value in record.items() if key != "email"}
print({**clean, "source": "crm"})

# Output: {'id': 1, 'city': 'Porto', 'source': 'crm'}
