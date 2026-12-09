# IAM Roles and Policies: Python: find excessive permissions

needed = {"s3:GetObject", "s3:ListBucket"}
granted = needed | {"s3:DeleteObject"}
print(sorted(granted - needed))

# Output: ['s3:DeleteObject']
