# Pub/Sub: Python: independent subscriptions

topic = ["a", "b"]
acknowledged = {"analytics": {"a"}, "email": set()}
print({name: [message for message in topic if message not in acks] for name, acks in acknowledged.items()})

# Output: {'analytics': ['b'], 'email': ['a', 'b']}
