# IAM Roles and Policies: What a job needs to read an encrypted object

needed = {"s3:GetObject", "s3:ListBucket", "kms:Decrypt"}
role = {"s3:GetObject", "s3:ListBucket"}
print(sorted(needed - role))

# Output: ['kms:Decrypt']
