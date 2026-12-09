# Privacy and GDPR: Python: minimization before storing

event = {"user_id": "u7", "email": "ana@example.com", "ip": "10.1.2.3", "page": "/shoes", "birth_date": "1990-05-01"}
needed = {"user_id", "page"}
print({k: v for k, v in event.items() if k in needed})

# Output: {'user_id': 'u7', 'page': '/shoes'}
