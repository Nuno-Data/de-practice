# Data Governance Basics

## Summary

Data governance is **the set of decisions, roles, policies and controls that make data trustworthy, secure and usable**. Good governance enables use. It is not only a list of restrictions.

## Key Concepts

| Area | Question it answers |
|---|---|
| Ownership | Who decides about this data? |
| Quality | Is it fit for use? |
| Metadata | What is it and where is it? |
| Security and access | Who may see or change it? |
| Privacy | Is personal data handled lawfully? |
| Lifecycle | How long is it kept? |
| Standards | Which names, definitions and formats are shared? |

- Central: one team decides. Federated: domains decide within shared rules
- Policies must be automated where possible, or they are ignored

## Deep Dive

**Why governance exists**

As soon as more than a few teams use data, three problems appear. Nobody knows which table is right, because five tables are called customers. Nobody knows who may use what, so either everything is open (risk) or everything is closed (no value). And nobody is accountable when data is wrong. Governance answers these with decisions made once and applied many times. A good one-line definition for interviews: governance makes sure the right people can use the right data in the right way, and can prove it.

**Governance is not a department**

Many programs fail because they start as a central committee writing policies. The documents are correct and ignored. Governance that works is built into daily tools: the catalog shows owners and quality, access requests go through a workflow that applies policy, CI rejects a model without description, a tag on a column automatically masks it. The test is simple: can a policy be checked by a machine? If not, it will drift.

**Operating models**

Centralized: one team owns standards, catalog and approvals. Consistent, but slow and a bottleneck. Decentralized: each domain does what it wants. Fast, but inconsistent definitions and gaps in security. Federated: a central team sets a small number of global rules (classification scheme, naming, security baseline, shared metrics) and provides platforms, and domains own their data products within those rules. This is the data mesh idea of federated computational governance. Most large companies aim for federated.

**Where to start**

Do not start by cataloging everything. Start with a problem the business feels: conflicting revenue numbers, an audit finding, a privacy request that took weeks. Pick the 10 to 20 most important data products, give them owners, definitions, classification, tests and access rules. Show the improvement. Then extend. Governance programs that try to boil the ocean lose support within a year.

**Policies worth having**

Classification scheme with protection per level. Access policy: who approves, how long access lasts, how it is reviewed. Retention schedule. Data quality expectations per tier. Naming and modeling standards. Metric definitions for key business numbers. Acceptable use, including AI training on data. Each policy needs an owner and a way to check compliance.

**Metrics for governance**

Coverage: share of tier 1 assets with owner, description, classification, tests. Speed: median time from access request to grant. Quality: incidents on governed assets. Usage: catalog searches and successful finds. Risk: number of sensitive columns without protection. Report these monthly, and governance becomes a measurable service instead of a cost.

**Governance and AI**

Models trained on data inherit its problems and its legal limits. Purpose limitation applies: data collected for delivery may not automatically be used for training. Lineage from training data to model, documentation of datasets, and access control on features and embeddings are now part of governance questions. Mentioning this shows you are current.

**Tools change, concepts stay**

Microsoft announced in November 2026 that Purview's data governance part retires, with maintenance until November 2027. Teams that kept owners, glossary and rules in Git and dbt metadata can publish them to a new catalog. Teams that kept them only in the tool must export and rebuild. Governance as code is the safest approach.

**Coverage of tier 1 assets**

```sql
CREATE TABLE assets AS SELECT * FROM (VALUES ('fct_sales', 1, 'ana', TRUE, 'internal'), ('dim_customer', 1, 'rui', FALSE, 'confidential'), ('fct_stock', 1, NULL, TRUE, NULL), ('tmp_a', 3, NULL, FALSE, NULL)) AS t(name, tier, owner, has_tests, classification);
SELECT name, (owner IS NULL)::INT + (NOT has_tests)::INT + (classification IS NULL)::INT AS gaps FROM assets WHERE tier = 1 ORDER BY gaps DESC, name;
```

**Result:** fct_stock 2 gaps, dim_customer 1, fct_sales 0. Work starts on the important assets with most gaps.

**A policy a machine can check**

```python
models = [{"name": "fct_sales", "description": "Daily sales", "owner": "sales"}, {"name": "int_tmp", "description": "", "owner": None}]
errors = [f"{m['name']}: missing {k}" for m in models for k in ("description", "owner") if not m[k]]
print(errors or "CI passes")
```

**Output:** ['int_tmp: missing description', 'int_tmp: missing owner']. A CI check enforces the rule on every change.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Catalog and business metadata | SageMaker Catalog, Glue Data Catalog | Knowledge Catalog |
| Fine-grained access | Lake Formation | BigQuery IAM, policy tags |
| Policy guardrails | Organizations SCPs, Config | Organization Policy |

## Examples

**Python: governance checklist for a data product**

```python
product = {"owner": "sales-team", "description": "Daily sales by store", "classification": None, "retention_days": 730, "tests": 6}
required = ["owner", "description", "classification", "retention_days", "tests"]
print([k for k in required if not product.get(k)])
```

**Output:** ['classification']

**SQL: governance coverage**

```sql
CREATE TABLE assets AS SELECT * FROM (VALUES ('sales', 'ana', 'internal'), ('customers', 'rui', 'confidential'), ('tmp_x', NULL, NULL), ('events', 'eva', NULL)) AS t(name, owner, classification);
SELECT ROUND(AVG(CASE WHEN owner IS NOT NULL THEN 100.0 ELSE 0 END), 1) AS owned_pct, ROUND(AVG(CASE WHEN classification IS NOT NULL THEN 100.0 ELSE 0 END), 1) AS classified_pct FROM assets;
```

**Result:** owned 75.0 percent, classified 50.0 percent

**Python: policy as code**

```python
policy = {"confidential": {"requires_encryption": True, "public_share": False}}
dataset = {"classification": "confidential", "encrypted": True, "shared_publicly": True}
rule = policy[dataset["classification"]]
print(dataset["encrypted"] == rule["requires_encryption"], dataset["shared_publicly"] == rule["public_share"])
```

**Output:** True False. Public sharing breaks the policy.

## Common Pitfalls

- Governance as documents nobody follows
- A central team that becomes a bottleneck
- Starting with tools before roles
- Rules that block work without explaining why

## Interview Questions

**1. What is data governance?**

Decisions, roles, policies and controls that make data trustworthy, secure, compliant and usable.

**2. Central or federated?**

Federated with shared rules fits large organizations. Central fits small ones or strict regulation.

**3. How do you measure governance?**

Share of important assets with owner, description, classification, tests, and time to get access.

## Interview Answers in Depth

**How would you introduce data governance in a company that has none?**

**Strong answer:** Start from a painful business problem, choose the most important data products, assign owners and stewards, define key terms and metrics, classify and secure sensitive data, add quality tests and a catalog entry, and automate checks in CI. Measure coverage and access time, then expand domain by domain.

**Follow-up: how do you avoid becoming a bottleneck?** Federated model: central rules and platform, domain ownership, self-service access with automatic policy.

**What is federated computational governance?**

**Strong answer:** Domains own their data, while a small set of global rules is enforced automatically by the platform, for example classification tags that trigger masking.

**Trap:** describing governance only as committees and documents.

**How do you show governance is working?**

**Strong answer:** Coverage of key assets, time to access, incidents and audit findings going down, and catalog usage going up.

## Links

- Ownership, Stewardship and Roles
- Data Catalogs and Metadata
