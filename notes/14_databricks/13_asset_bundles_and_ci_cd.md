# Asset Bundles and CI-CD

## Summary

Bundles define project resources and deploy them to environments. Databricks now uses the name **Declarative Automation Bundles** for this feature.

## Key Concepts

| Item | Purpose |
|---|---|
| databricks.yml | Bundle configuration |
| Target | Development or production environment |
| Resource | Job, pipeline or other object |
| Artifact | Built package |
| Validate | Check configuration |
| Deploy | Apply a reviewed version |

- Production deployments should use a controlled identity
- Bundles do not replace tests

## AWS and GCP

| CI-CD | AWS | GCP |
|---|---|---|
| Build | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |
| Cloud infrastructure | Terraform | Terraform |
| Identity | Federation where supported | Federation where supported |

## Examples

**Python: validate target policy**

```python
targets = {"dev": {"mode": "development", "owner": "me"}, "prod": {"mode": "production", "owner": "service-principal"}}

def errors(name, target):
    if name == "prod" and target["owner"] == "me":
        return ["personal owner"]
    return [] if target["mode"] else ["mode missing"]

print({name: errors(name, target) for name, target in targets.items()})
```

**Output:** {'dev': [], 'prod': []}

**Pytest: test logic before deployment**

```python
def total(rows):
    return sum(row["total"] for row in rows if row["status"] == "paid")

def test_total():
    assert total([{"status": "paid", "total": 20}, {"status": "cancelled", "total": 50}]) == 20
```

**Result:** 1 passed

**Bundle configuration (shortened)**

```text
bundle:
  name: sales

include:
  - resources/*.yml

targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
```

**CLI**

```text
databricks bundle validate --target dev
databricks bundle deploy --target dev
databricks bundle run daily_sales --target dev
```

## Common Pitfalls

- Deploying an untested branch
- Sharing one production identity with every project
- Putting secrets in bundle files

## Interview Questions

**1. What is a bundle?**

A version-controlled definition of a Databricks project and its resources.

**2. How do targets help?**

They separate environment settings and deployment behavior.

**3. What should CI check?**

Tests, formatting, configuration, permissions and deployment behavior.

## Links

- CI-CD for Data Pipelines and Schema Changes
- Terraform in CI and Best Practices
