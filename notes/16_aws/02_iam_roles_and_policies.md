# IAM Roles and Policies

## Summary

IAM policies decide **who may perform which action on which resource under which conditions**. Prefer temporary role credentials and least privilege.

## Key Concepts

| Item | Purpose |
|---|---|
| User | Long-term identity when truly needed |
| Role | Assumable identity with temporary credentials |
| Identity policy | Permissions attached to an identity |
| Resource policy | Permissions attached to a resource |
| Trust policy | Who may assume a role |
| Permission boundary | Maximum identity-policy permissions |

- An explicit deny overrides an allow
- Cross-account access often needs permissions on both sides

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Workload identity | IAM role | Service account |
| Federation | IAM Identity Center, OIDC roles | Workforce or Workload Identity Federation |
| Conditions | Policy conditions | IAM conditions |

## Examples

**Python: explicit deny (simulation)**

```python
def decision(statements, action):
    effects = [effect for effect, actions in statements if action in actions]
    return "deny" if "Deny" in effects or "Allow" not in effects else "allow"

policy = [("Allow", {"s3:GetObject", "s3:PutObject"}), ("Deny", {"s3:PutObject"})]
print(decision(policy, "s3:GetObject"), decision(policy, "s3:PutObject"), decision(policy, "s3:DeleteObject"))
```

**Output:** allow deny deny. Real evaluation includes more policy types.

**Python: find excessive permissions**

```python
needed = {"s3:GetObject", "s3:ListBucket"}
granted = needed | {"s3:DeleteObject"}
print(sorted(granted - needed))
```

**Output:** ['s3:DeleteObject']

**Python: check wildcards**

```python
policy = {"Action": ["s3:*"], "Resource": "*"}
print(any("*" in action for action in policy["Action"]), policy["Resource"] == "*")
```

**Output:** True True. This needs review.

**Least-privilege policy example**

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::example-data"},
    {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::example-data/raw/*"}
  ]
}
```

## Common Pitfalls

- Storing access keys in code
- Confusing bucket and object ARNs
- Giving a trusted service more access than it needs

## Interview Questions

**1. Role or user?**

A role provides temporary credentials after being assumed. A user can have long-term credentials.

**2. Identity or resource policy?**

One is attached to an identity, the other to a resource.

**3. What does explicit deny do?**

It overrides an applicable allow.

## Links

- Access Control: RBAC and ABAC
- Secrets Management
