# Entra ID and Managed Identities

## Summary

Microsoft Entra ID (formerly Azure Active Directory) holds identities. **Managed identities let Azure resources get tokens without a stored secret**, and role assignments decide what those identities can reach.

## Key Concepts

| Item | Purpose |
|---|---|
| User and group | People. Grant roles to groups |
| Service principal | Identity of an application |
| System-assigned identity | Created and deleted with one resource |
| User-assigned identity | Independent, shared by several resources |
| Workload identity federation | Trust an outside token, for example GitHub |
| Role assignment | Identity plus role plus scope |
| Conditional Access | Rules for sign-in: device, location, MFA |
| PIM | Time-limited activation of strong roles |

- Control plane roles manage a resource. Data plane roles read its data
- Owner on a storage account does not by itself include reading blobs with Entra ID

## Deep Dive

**Authentication and authorization**

Entra ID proves who you are and issues a token. Azure RBAC, ACLs or the service itself decide what you may do. A valid token with a 403 response means the second part failed. A 401 means the first. This distinction saves hours.

**What happens with a managed identity**

The job asks a local endpoint that only exists inside the Azure resource. Azure checks the resource, calls Entra ID with a certificate that you never see, and returns an access token for a specific audience, for example https://storage.azure.com/. The token lives about an hour or longer and libraries renew it. A token for storage is not accepted by Key Vault, because the audience is different. Wrong audience is a frequent error.

**Two planes**

Control plane: create, configure and delete the storage account. Data plane: read and write blobs. Contributor has control actions and no blob data actions. It can however list account keys, which give everything. So disable shared key access in the account, or Contributor is a hidden data reader. This is the strongest security answer on the page.

**System or user assigned**

System-assigned is clear for audit and disappears with the resource. But recreate the resource and all role assignments are lost, because the identity is new. User-assigned lets you grant roles once before deployment, and several compute resources share it. For frequent rebuilds by Terraform, user-assigned is easier. Do not share one identity across environments.

**DefaultAzureCredential**

It tries environment variables, workload identity, managed identity, and developer logins such as Azure CLI. The same code works on laptop and cloud. The danger: in production it may pick an unexpected credential. Set the client ID of the user-assigned identity, or use ManagedIdentityCredential there.

**Federation**

GitHub, GitLab or Kubernetes issue a signed token with a subject such as repo:org/app:environment:prod. Entra ID is configured to trust issuer, subject and audience and exchanges it for an Azure token. No secret is stored. If the subject trusts any branch, any pull request can deploy. Restrict to the environment, with required reviewers there.

**Human access**

Groups for roles, MFA and Conditional Access, PIM so that Owner is activated for some hours with a reason. Access reviews remove old members. Two break-glass accounts are excluded from Conditional Access, strongly protected, and alarmed.

**Application permissions**

Delegated permission acts as the signed-in user. Application permission acts as the app itself, often over everything. Admin consent to an app with broad Microsoft Graph permission is a serious event.

**Debugging a 403**

Read the token: object ID, audience, tenant. Check role and scope. Wait, because assignment takes minutes to spread. Then the firewall, as storage also returns 403 when the network is not allowed. Then ACLs on each parent directory. Many people add roles for an hour while the cause is the network.

**Trust conditions of a federated credential**

```python
trusted = {"issuer": "https://token.actions.githubusercontent.com", "subject": "repo:acme/lake:environment:prod", "audience": "api://AzureADTokenExchange"}

def accepted(token):
    return all(token.get(k) == v for k, v in trusted.items())

good = dict(trusted)
other = {**trusted, "subject": "repo:acme/lake:pull_request"}
print(accepted(good), accepted(other))
```

**Output:** True False. Signature and expiry are checked too in reality.

**A token is for one audience**

```python
token = {"aud": "https://storage.azure.com", "oid": "id-1"}
for service in ("https://storage.azure.com", "https://vault.azure.net"):
    print(service, token["aud"] == service)
```

**Output:** https://storage.azure.com True, https://vault.azure.net False

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Workload identity | Managed identity | IAM role | Service account |
| Outside workload | Federated credential | OIDC role | Workload Identity Federation |
| Elevated access | PIM | Identity Center with temporary sessions | Privileged Access Manager |

## Examples

**Python: control and data plane (simulation)**

```python
roles = {
    "Owner": {"control:*"},
    "Storage Blob Data Reader": {"data:read"},
    "Storage Blob Data Contributor": {"data:read", "data:write"},
}

def can(assigned, action):
    return any(action in roles[r] for r in assigned)

print(can(["Owner"], "data:read"), can(["Owner", "Storage Blob Data Reader"], "data:read"))
```

**Output:** False True

**Python: which identity type**

```python
def choose(consumers, outside_azure):
    if outside_azure:
        return "workload identity federation"
    return "user-assigned" if consumers > 1 else "system-assigned"

print(choose(1, False), choose(5, False), choose(1, True), sep=" | ")
```

**Output:** system-assigned | user-assigned | workload identity federation

**Python: is a cached token still usable**

```python
from datetime import datetime, timedelta

now = datetime(2026, 12, 1, 12, 0)
expires = datetime(2026, 12, 1, 12, 4)
print("refresh" if expires - now < timedelta(minutes=5) else "use")
```

**Output:** refresh

**Python SDK: read a secret without a stored password**

```text
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

client = SecretClient("https://kv-data-dev.vault.azure.net", DefaultAzureCredential())
password = client.get_secret("source-db-password").value
```

## Common Pitfalls

- Client secrets in code or pipeline variables
- Assuming Owner can read data
- Granting roles to people instead of groups
- Forgetting that a new role assignment needs some minutes

## Interview Questions

**1. System-assigned or user-assigned?**

System-assigned belongs to one resource. User-assigned is independent and fits many resources or frequent re-creation.

**2. Service principal or managed identity?**

A managed identity is a service principal whose credentials Azure manages. Use a normal service principal only where that is impossible.

**3. How does GitHub deploy without a secret?**

Entra ID trusts GitHub's OIDC token for one repository and environment, and exchanges it.

## Interview Answers in Depth

**How does a pipeline read the data lake without secrets?**

**Strong answer:** The compute has a managed identity. It gets a short-lived token for storage, and has Storage Blob Data Reader on the needed container. Shared keys are disabled, the network is private, and access is logged.

**Follow-up: from outside Azure?** Workload identity federation with a narrow subject.

**An Owner gets 403 reading a blob. Why?**

**Strong answer:** Owner has control plane rights and not data actions. They need a data role, or an ACL. I also check the storage firewall.

**Trap:** solving it with account keys.

**When is a client secret acceptable?**

**Strong answer:** Only where neither managed identity nor federation is possible. Then in Key Vault, with short life, rotation and an alert before expiry.

## Links

- Access Control: RBAC and ABAC
- Secrets Management
