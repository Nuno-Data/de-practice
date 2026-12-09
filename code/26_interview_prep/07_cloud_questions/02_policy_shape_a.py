# Cloud Questions: Policy shape (AWS, least privilege on one prefix)

import json

policy = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::example-lake/raw/orders/*"}, {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::example-lake", "Condition": {"StringLike": {"s3:prefix": ["raw/orders/*"]}}}]}
actions = sorted(a for s in policy["Statement"] for a in ([s["Action"]] if isinstance(s["Action"], str) else s["Action"]))
print(actions, "*" in json.dumps(policy["Statement"][0]["Action"]))

# Output: ['s3:GetObject', 's3:ListBucket', 's3:PutObject'] False. Three specific actions on one prefix and no wildcard actions. Checked as JSON only, not applied to an AWS account.
