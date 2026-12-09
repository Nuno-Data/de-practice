# Project 6: End-to-End Cloud Platform with Terraform: Python: a policy check on a Terraform plan (as JSON)

plan = {"resource_changes": [
    {"address": "aws_s3_bucket.raw", "type": "aws_s3_bucket", "change": {"after": {"tags": {"env": "dev", "owner": "data"}}}},
    {"address": "aws_s3_bucket.tmp", "type": "aws_s3_bucket", "change": {"after": {"tags": {"env": "dev"}}}},
    {"address": "aws_s3_bucket_public_access_block.raw", "type": "aws_s3_bucket_public_access_block", "change": {"after": {"block_public_acls": True}}}]}
required = {"env", "owner"}
problems = [r["address"] for r in plan["resource_changes"] if r["type"] == "aws_s3_bucket" and not required <= set((r["change"]["after"] or {}).get("tags") or {})]
print(problems)

# Output: ['aws_s3_bucket.tmp']. In CI, terraform show -json produces this structure; a small check like this (or OPA, Checkov, tflint rules) fails the pull request when tags are missing.
