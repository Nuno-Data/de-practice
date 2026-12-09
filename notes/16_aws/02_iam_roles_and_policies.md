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

## Deep Dive

**How a request is decided**

Start with implicit deny. Any explicit deny ends with no. Then the action must be allowed and remain inside all limits: organization SCP, resource control policy, permissions boundary, session policy. Inside one account an allow in identity or resource policy is usually enough. Across accounts both sides must allow. If you can tell this in order, you pass most IAM questions.

**Two policies on a role**

Trust policy: who may assume it. Permission policy: what it may do. A Glue job fails to start if the trust policy does not name glue.amazonaws.com, and fails while reading if the permission is missing. And the person who creates the job needs iam:PassRole for that role. PassRole is the hidden third actor: whoever may pass a powerful role to a service gains its power. Restrict by role ARN and service.

**Temporary credentials**

STS gives access key, secret and session token for minutes to hours. Use roles for EC2, Lambda, Glue, EMR. For GitHub Actions: OIDC provider with a condition on repository and branch or environment. For another company: role with external ID, to prevent the confused deputy, where a service acting for many customers is tricked into using your role.

**S3 access has many doors**

Identity policy, bucket policy, Block Public Access, access points, VPC endpoint policy, KMS key policy, Lake Formation. An access denied with correct S3 permission is often KMS: to read you need kms:Decrypt, to write kms:GenerateDataKey. This is the single most frequent practical AWS question for data engineers. Also ListBucket applies to the bucket ARN, GetObject to the objects ARN with /*. Without ListBucket a missing object returns 403 rather than 404.

**Least privilege in practice**

Start from the job: read prefix raw/orders, write prefix clean/orders, one key, its own log group, one catalog database. Generate from access history with Access Analyzer, then narrow. Never "s3:*" on "*". Separate roles per job, so a compromised job has limited reach and audit is clear.

**Attribute-based access**

Tags on principals and resources: allow when aws:PrincipalTag/team equals aws:ResourceTag/team. Scales to many teams, if who may change tags is protected.

**Useful conditions**

aws:SourceVpce for only through my endpoint, aws:PrincipalOrgID for only my organization, aws:SecureTransport for TLS, s3:prefix for listing. Deny with NotPrincipal and similar negations are dangerous: easy to lock yourself out.

**Detecting trouble**

CloudTrail shows who did what. Access Analyzer finds resources shared outside. Credential report lists old keys. Alert on root login, policy change, new access key, and StopLogging.

**Break glass**

An emergency role with strong rights, alarmed on every use, tested twice a year. Without it, people keep permanent admin rights "just in case".

**Evaluate a request in order**

```python
def decide(action, denies, limits, identity, resource, cross_account=False):
    if action in denies:
        return "explicit deny"
    if not all(action in limit for limit in limits):
        return "outside a limit"
    ok = (action in identity and action in resource) if cross_account else (action in identity or action in resource)
    return "allow" if ok else "implicit deny"

r = {"s3:GetObject"}
print(decide("s3:GetObject", set(), [r], r, set()), decide("s3:GetObject", set(), [r], r, set(), True), decide("s3:GetObject", r, [r], r, r), sep=" | ")
```

**Output:** allow | implicit deny | explicit deny. The same identity permission is not enough across accounts. Simplified model.

**What a job needs to read an encrypted object**

```python
needed = {"s3:GetObject", "s3:ListBucket", "kms:Decrypt"}
role = {"s3:GetObject", "s3:ListBucket"}
print(sorted(needed - role))
```

**Output:** ['kms:Decrypt']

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

## Interview Answers in Depth

**A Glue job gets Access Denied on S3 although the policy allows it. What do you check?**

**Strong answer:** The exact action and ARN, the assumed role, bucket policy and explicit denies, KMS key policy, VPC endpoint policy, Block Public Access if relevant, Lake Formation, SCP, object ownership. CloudTrail shows the principal. KMS is the usual cause.

**Trap:** adding AdministratorAccess to see if it works, and leaving it.

**Role or user?**

**Strong answer:** Roles with temporary credentials for workloads and federated people. Users with long-term keys only for rare systems without another option, with rotation and limits.

**How do you give another account access to your bucket?**

**Strong answer:** Either a bucket policy for their role plus their identity policy plus KMS grant, or a role in my account which they assume. With data governance, Lake Formation or sharing features. I restrict prefix, add conditions, and log.

**Follow-up: who owns objects they write?** With bucket owner enforced, my account.

## Links

- Access Control: RBAC and ABAC
- Secrets Management
