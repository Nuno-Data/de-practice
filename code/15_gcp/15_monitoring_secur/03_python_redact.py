# Monitoring, Security and Certification: Python: redact a log field

event = {"run_id": "r1", "email": "ana@example.com", "rows": 20}
print({key: "REDACTED" if key == "email" else value for key, value in event.items()})

# Output: run and row data remain, while email is REDACTED.
