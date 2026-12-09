# IAM and Service Accounts

## Summary

IAM grants a **principal a role on a resource**. Service accounts identify workloads and should have only the access they need.

## Key Concepts

| Term | Meaning |
|---|---|
| Principal | User, group, service account or federated identity |
| Permission | One allowed action |
| Role | Set of permissions |
| Policy binding | Connects principals and roles |
| Workload Identity Federation | External identity without a long-lived key |

- Parent grants can be inherited
- Prefer predefined or carefully designed custom roles over basic roles
- Avoid service-account key files when identity federation works

## Deep Dive

**The sentence that explains IAM**

Who (principal) can do what (role) on which resource, possibly under a condition. Everything is a binding of these. Policies at all levels are added together: you cannot remove an inherited permission by a lower policy, although deny policies exist for explicit prohibition. That means a broad grant on the organization cannot be repaired in the project.

**Three kinds of role**

Basic (Owner, Editor, Viewer): thousands of permissions, old, avoid. Predefined: per service, such as BigQuery Data Viewer. Custom: your own list, which you must maintain when services add permissions. Start with predefined at a narrow resource, and create custom only for a measured reason.

**BigQuery needs two permissions**

To query, a person needs Job User on the project that runs and pays, and Data Viewer on the dataset that is read. They may be different projects: an analyst runs in analytics-dev and reads from sales-prod. This separates compute cost from data ownership. The most common access question in GCP interviews.

**A service account is two things**

It is an identity (it can receive roles) and a resource (others may be allowed to act as it). Whoever has Service Account User or Token Creator on a powerful account has its power. So a person with few direct roles can become administrator by impersonation. Reviewers check this path.

**No keys**

A JSON key is a password without expiry that ends in Git, laptops and chat. Alternatives: attached service account (for Cloud Run, VMs, Dataflow), Workload Identity Federation (GitHub Actions, AWS, Azure), impersonation for people. An organization policy can forbid key creation. If a key must exist: short life, secret manager, rotation and alert on use from a new place.

**Federation in practice**

The external system issues a signed token. Google exchanges it for a short-lived credential if conditions match, for example repository and branch. The frequent error is a condition on the organization only: then any repository in it, even a test one, may act as production.

**Conditions and time limits**

Grants can be valid until a date or only for resource names with a prefix. For an incident give a role for four hours rather than forever. Privileged access management formalizes request, approval and expiry.

**Default service accounts**

Some services used a default account with broad rights. Create one account per workload with minimal roles. If five pipelines share one account, audit logs cannot say which pipeline deleted a table.

**Diagnosing permission denied**

Read the error: principal, permission, resource. Check that you look at the correct principal (often a service account and not you). Policy Troubleshooter explains. Other layers: VPC Service Controls, organization policy, row policies, API not enabled, or billing. IAM changes can need minutes to take effect.

**Reviews**

Recommender shows roles with unused permissions in 90 days. Remove them monthly. Search for allUsers and allAuthenticatedUsers: the latter means every Google account in the world.

**Hidden power through impersonation**

```python
roles = {"dev": {"viewer"}, "sa-deploy": {"project admin"}, "sa-report": {"viewer"}}
can_act_as = {"dev": ["sa-report", "sa-deploy"]}

def effective(p):
    found = set(roles.get(p, set()))
    for target in can_act_as.get(p, []):
        found |= effective(target)
    return found

print(sorted(roles["dev"]), sorted(effective("dev")))
```

**Output:** ['viewer'] ['project admin', 'viewer']

**Two permissions for one query**

```python
job_user = {("ana", "analytics-dev")}
data_viewer = {("ana", "sales-prod.orders_ds")}

def can_query(person, run_project, dataset):
    return (person, run_project) in job_user and (person, dataset) in data_viewer

print(can_query("ana", "analytics-dev", "sales-prod.orders_ds"), can_query("ana", "sales-prod", "sales-prod.orders_ds"))
```

**Output:** True False. Ana can read the data, but cannot run jobs paid by sales-prod.

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Workload identity | IAM role | Service account |
| Temporary external access | IAM federation | Workload Identity Federation |
| Access analysis | IAM Access Analyzer | IAM recommender and Policy Analyzer |

## Examples

**Python: least-privilege check (simulation)**

```python
needed = {"bigquery.jobs.create", "bigquery.tables.getData"}
granted = needed | {"bigquery.tables.delete"}
print(sorted(granted - needed), needed <= granted)
```

**Output:** ['bigquery.tables.delete'] True

**Python: inherited access (simulation)**

```python
grants = {"organization": {"auditor"}, "project": {"engineer"}, "dataset": {"analyst"}}
effective = set().union(*grants.values())
print(sorted(effective))
```

**Output:** ['analyst', 'auditor', 'engineer']. Real policies also include denies and conditions.

**Python: find risky key age**

```python
keys = [{"account": "loader", "days": 12}, {"account": "old", "days": 180}]
print([key["account"] for key in keys if key["days"] > 90])
```

**Output:** ['old']

**gcloud: grant a role after review**

```text
gcloud projects add-iam-policy-binding PROJECT_ID --member="serviceAccount:loader@PROJECT_ID.iam.gserviceaccount.com" --role="roles/bigquery.jobUser"
```

## Common Pitfalls

- Granting Editor to a pipeline
- Committing a JSON key
- Forgetting job and data permissions are separate in BigQuery

## Interview Questions

**1. Service account or user account?**

A service account represents a workload. A user account represents a person.

**2. Why federation?**

It avoids long-lived downloaded keys.

**3. What does least privilege mean?**

Only the access needed, for the needed resource and time.

## Interview Answers in Depth

**A user has BigQuery Data Viewer but cannot query. Why?**

**Strong answer:** They also need permission to create jobs in some project, such as Job User. Otherwise the table's location, a row policy, a service perimeter or a view without authorization may be the reason. I check the exact error and the principal.

**How does GitHub Actions access GCP securely?**

**Strong answer:** Workload Identity Federation: OIDC token, pool and provider with conditions on repository, branch or environment, short-lived credentials for a service account with minimum roles. No stored key.

**Follow-up: what is the typical mistake?** Too broad a condition, or the deploy account is Owner.

**Trap:** storing a JSON key as a secret and calling it safe.

**How do you handle least privilege over time?**

**Strong answer:** One account per workload, group-based roles, temporary elevation, usage recommendations, quarterly review and alerts on policy change.

## Links

- Access Control: RBAC and ABAC
- Secrets Management
