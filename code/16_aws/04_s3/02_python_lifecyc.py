# S3: Python: lifecycle decision

def action(age):
    return "expire" if age >= 365 else "deep archive" if age >= 180 else "infrequent" if age >= 30 else "standard"

print([action(age) for age in [10, 60, 200, 400]])

# Output: standard, infrequent, deep archive, expire
