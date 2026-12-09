# GitHub Actions: OIDC trust condition

claims = {"repository": "acme/data-platform", "environment": "prod", "ref": "refs/heads/main"}
trust = {"repository": "acme/data-platform", "environment": "prod"}
fork = {**claims, "repository": "someone/data-platform"}
print(all(claims[k] == v for k, v in trust.items()), all(fork[k] == v for k, v in trust.items()))

# Output: True False. Only the expected repository and environment receive cloud credentials.
