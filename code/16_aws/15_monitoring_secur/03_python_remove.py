# Monitoring, Security and Certification: Python: remove sensitive log values

event = {"run_id": "r1", "token": "secret-value", "rows": 20}
print({key: "REDACTED" if key == "token" else value for key, value in event.items()})

# Output: the token is REDACTED, while other values remain.
