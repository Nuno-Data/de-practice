# IAM Roles and Policies: Python: check wildcards

policy = {"Action": ["s3:*"], "Resource": "*"}
print(any("*" in action for action in policy["Action"]), policy["Resource"] == "*")

# Output: True True. This needs review.
