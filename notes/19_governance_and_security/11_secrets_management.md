# Secrets Management

## Summary

Secrets are **passwords, tokens, keys and certificates**. Keep them out of code, store them in a secret manager, give them short lives, rotate them, and prefer identities without secrets.

## Key Concepts

| Practice | Why |
|---|---|
| Secret manager | Central, encrypted, audited storage |
| Workload identity | No secret to steal at all |
| Short-lived credentials | Leaks expire quickly |
| Rotation | Limits the use of a leaked secret |
| Secret scanning | Finds secrets in code and history |
| Least privilege per secret | One leak does not open everything |

- Environment variables are better than code, worse than a secret manager
- A secret in Git history stays there after deletion

## Deep Dive

**Why secrets leak**

Developers paste a password into a notebook to test, commit a config file, print a connection string in a log, share credentials in chat, or bake a key into a container image. Public repositories are scanned by attackers within minutes of a push. Private repositories leak too, through forks, backups and former employees. Most cloud breaches involving data start with a leaked credential, not with a broken algorithm.

**Best secret: no secret**

Workload identity removes secrets entirely. A job on AWS assumes an IAM role, on Google Cloud uses a service account through metadata, on Azure uses a managed identity. CI systems use OIDC federation to get short-lived cloud tokens. Databases support IAM or Entra authentication with tokens instead of passwords. Every secret removed is one that cannot leak.

**Secret managers**

For what remains (third-party API keys, legacy database passwords), use AWS Secrets Manager, Google Secret Manager, Azure Key Vault or HashiCorp Vault. They encrypt at rest with a key service, control access per secret with IAM, log every read, version values, and support rotation. Applications fetch at startup or through platform integrations such as Kubernetes CSI drivers, Airflow secret backends or Databricks secret scopes.

**Dynamic secrets**

Vault and some cloud features create credentials on demand: a database user valid for one hour, created for this job run and dropped afterwards. A leaked credential expires before it is useful, and each job has its own identity in database logs. This is the strongest pattern for databases that do not support token auth.

**Rotation**

Rotate on a schedule and immediately after suspicion. The hard part is rotating without downtime: use two valid versions during the change (create new, update consumers, revoke old), or clients that refetch on authentication failure. Test rotation regularly: a rotation procedure that has never run will fail during an incident.

**Detecting leaks**

Pre-commit hooks and CI scanners (gitleaks, trufflehog, GitHub secret scanning with push protection) block commits with secrets. Scan container images and notebooks. Scan logs for patterns. Cloud providers and GitHub notify when keys from their platforms appear publicly.

**When a secret leaks**

Revoke and rotate immediately, before anything else: deleting the commit does not help, the value is already copied. Then check logs for use of the secret since the leak, assess data accessed, clean history if needed, and find why it was possible. Treat it as a security incident with a review.

**Secrets in data tools**

Airflow connections stored in a secret backend instead of the metadata database. dbt profiles reading environment variables populated from a secret manager. Spark jobs reading secrets through the platform, never as command line arguments, which appear in process lists and UI. Notebook outputs cleared and secret values redacted: Databricks redacts secret scope values in outputs.

**Least privilege per secret**

One secret per consumer and purpose, so revoking one does not break everything and logs show who used what. A single shared admin password for all pipelines makes every leak a full compromise and every rotation a big project.

**Zero-downtime rotation with two versions**

```python
valid = {"v1"}
clients = {"job_a": "v1", "job_b": "v1"}
valid.add("v2")
clients = {c: "v2" for c in clients}
ok_during = all(v in valid for v in clients.values())
valid.discard("v1")
print(ok_during, all(v in valid for v in clients.values()), sorted(valid))
```

**Output:** True True ['v2']. Clients move to v2 while both are valid, then v1 is revoked.

**Redact secrets before logging**

```python
import re

line = "connecting with postgresql://etl:S3cret!@db:5432/sales token=abc123"
print(re.sub(r"(://[^:]+:)[^@]+@", r"\1****@", re.sub(r"token=\S+", "token=****", line)))
```

**Output:** connecting with postgresql://etl:****@db:5432/sales token=****

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Secret store | Secrets Manager, Parameter Store | Secret Manager |
| No-secret identity | IAM roles, OIDC federation | Service accounts, Workload Identity Federation |
| Detect leaks | Macie for S3, repository secret scanning | Sensitive Data Protection, repository secret scanning |

## Examples

**Python: read from the environment, never hard-code**

```python
import os

os.environ["DB_PASSWORD"] = "example-only"
password = os.environ.get("DB_PASSWORD")
print("found" if password else "missing", "****")
```

**Output:** found ****. The value itself is never printed.

**Python: a simple secret scan**

```python
import re

code = 'db = connect(user="app", password="hunter2")\nkey = "AKIA1234567890ABCDEF"\nname = "orders"'
patterns = {"password": r"password\s*=\s*\"[^\"]+\"", "aws_key_id": r"AKIA[0-9A-Z]{16}"}
print([n for n, p in patterns.items() if re.search(p, code)])
```

**Output:** ['password', 'aws_key_id']

**Python: secret age check**

```python
from datetime import date

secrets = {"db_reader": date(2026, 1, 10), "api_token": date(2026, 10, 1)}
print([n for n, created in secrets.items() if (date(2026, 12, 4) - created).days > 90])
```

**Output:** ['db_reader']

## Common Pitfalls

- Secrets in notebooks, logs or error messages
- One shared admin password for all jobs
- Rotation that breaks jobs because nobody tested it
- Deleting a leaked secret from Git instead of revoking it

## Interview Questions

**1. Where do pipeline credentials live?**

In a secret manager, accessed by the job's identity, or replaced by workload identity entirely.

**2. A secret was pushed to GitHub. What now?**

Revoke and rotate immediately, check logs for use, then clean history and add scanning.

**3. Why short-lived credentials?**

A leaked credential stops working soon, which limits damage.

## Interview Answers in Depth

**How do your pipelines authenticate to databases and cloud services?**

**Strong answer:** Through workload identities and token authentication wherever supported. Remaining secrets live in a secret manager, fetched at runtime by the job's identity, scoped per pipeline, rotated automatically and tested. Scanning blocks secrets in code.

**Follow-up: and in CI?** OIDC federation to cloud roles, no stored cloud keys.

**A developer committed an API key yesterday. What do you do?**

**Strong answer:** Revoke and replace the key immediately, check usage logs since the commit, rewrite history if the repository is shared, add push protection and scanning, and replace the key with an identity-based method if possible.

**Trap:** only removing the line in a new commit.

**Why are short-lived credentials better?**

**Strong answer:** They expire before an attacker can use a leaked copy, and they force automation of renewal, which also makes rotation trivial.

## Links

- Encryption and Key Management
- Entra ID and Managed Identities
