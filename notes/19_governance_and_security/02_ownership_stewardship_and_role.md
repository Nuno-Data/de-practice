# Ownership, Stewardship and Roles

## Summary

Governance works through people. **Owners are accountable, stewards look after meaning and quality, custodians run the technology**, and consumers use data within agreed rules.

## Key Concepts

| Role | Responsibility |
|---|---|
| Data owner | Accountable: approves access, sets rules, accepts risk |
| Data steward | Definitions, quality rules, metadata, issue follow-up |
| Data custodian | Storage, security, backups, pipelines |
| Data producer | Creates data, keeps the contract |
| Data consumer | Uses data as agreed |
| Governance council | Shared standards and conflicts |
| DPO | Data protection officer, required in some cases by GDPR |

- One accountable owner per data product, not a committee
- RACI makes responsibility explicit

## Deep Dive

**Accountability is the core**

Every governance question eventually asks: who decides? Who approves Ana's request to read customer data? Who decides whether a status code is valid? Who accepts the risk of keeping data longer? Without a named owner, these decisions go to whoever is loudest or to nobody, and the data team ends up deciding things it should not, such as legal retention.

**Owner**

A senior person or team in the business area that creates or depends on the data: head of sales for sales data, HR for employee data. Accountable for: who has access, which uses are allowed, quality targets, retention, and risk acceptance. The owner does not do the daily work. Assign ownership to a role or team, not to a person by name, so it survives people leaving, and keep the person filling the role in a directory.

**Steward**

The person who knows the data's meaning in detail: definitions, valid values, business rules, known problems. They curate catalog entries, review quality failures, answer questions, and propose rule changes. Stewardship needs time in the job description. A steward role added on top of a full job, with no time, exists only on paper.

**Custodian**

Usually engineering or platform teams: they store, move, secure and back up the data according to the owner's rules. They implement access controls but do not decide who should have access. This separation matters in interviews: engineers should not be owners of business data, but they are owners of platform components and of the pipelines.

**Producers and consumers**

Producers create data, often application teams, and keep the contract. Consumers use it within agreed purposes and report problems. In a data mesh, a domain team is both producer and owner of its data products, with a product owner role.

**Councils and the DPO**

A governance council of domain representatives decides shared standards and resolves conflicts, such as two definitions of active customer. The data protection officer, required under GDPR for public bodies and for organizations whose core activities involve large-scale monitoring or special category data, advises and monitors privacy compliance independently. The DPO is not the owner of personal data.

**RACI**

Responsible (does the work), Accountable (one person who decides and answers), Consulted, Informed. Exactly one A per activity. Typical activities: approve access, define a metric, fix a quality issue, change a schema, delete data, restore from backup. Writing the RACI once prevents arguments during incidents.

**Making ownership real**

Ownership metadata in the catalog and in code (dbt meta, table tags). Alerts routed to owners. Access requests routed to owners. Quarterly review: owners confirm their assets, retire unused ones, and check access lists. Orphan detection: assets whose owner team no longer exists. Ownership without these mechanisms is a spreadsheet nobody updates.

**Conflicts**

When finance and sales define revenue differently, both may be right for their purpose. Resolution: name both metrics clearly (booked revenue, recognized revenue), document the difference, and let the council choose which is shown in company reports. Hiding the difference causes repeated incidents.

**Access approvals routed to owners**

```python
owners = {"hr": "head-of-hr", "sales": "sales-ops"}
requests = [{"user": "ana", "dataset": "hr.salaries", "purpose": "audit"}, {"user": "rui", "dataset": "web.clicks", "purpose": "analysis"}]
for r in requests:
    print(r["dataset"], "->", owners.get(r["dataset"].split(".")[0], "no owner: escalate"))
```

**Output:** hr.salaries -> head-of-hr, web.clicks -> no owner: escalate

**Assets with no activity to retire**

```sql
CREATE TABLE usage AS SELECT * FROM (VALUES ('fct_sales', DATE '2026-12-03'), ('old_report', DATE '2025-06-01'), ('dim_store', DATE '2026-11-20')) AS t(asset, last_query);
SELECT asset FROM usage WHERE last_query < DATE '2026-12-04' - INTERVAL 180 DAY;
```

**Result:** old_report. The owner decides to archive it, which saves cost and reduces risk.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Owner metadata | Tags, SageMaker Catalog owners | Labels, Knowledge Catalog aspects |
| Access approval | SageMaker Catalog subscription requests | Knowledge Catalog and IAM requests |

## Examples

**Python: RACI check**

```python
raci = {"approve access": {"owner": "A", "steward": "C", "custodian": "R"}, "define metric": {"owner": "A", "steward": "R"}, "restore backup": {"custodian": "R"}}
print([task for task, roles in raci.items() if list(roles.values()).count("A") != 1])
```

**Output:** ['restore backup']. Every task needs exactly one accountable role.

**SQL: assets whose owner left**

```sql
CREATE TABLE assets AS SELECT * FROM (VALUES ('sales', 'ana'), ('stock', 'old_user'), ('hr', 'rui')) AS t(name, owner);
CREATE TABLE employees AS SELECT * FROM (VALUES ('ana'), ('rui')) AS t(login);
SELECT name FROM assets WHERE owner NOT IN (SELECT login FROM employees);
```

**Result:** stock

**Python: route an issue to the steward**

```python
stewards = {"finance": "fin-stewards", "sales": "sales-stewards"}
issue = {"table": "sales.orders", "problem": "unknown status code"}
print(stewards.get(issue["table"].split(".")[0], "governance-team"))
```

**Output:** sales-stewards

## Common Pitfalls

- Making the data team owner of all data
- Owners as individuals instead of roles or teams that persist
- Stewards without time allocated
- Nobody accountable for shared datasets

## Interview Questions

**1. Owner or steward?**

The owner is accountable and decides. The steward manages definitions and quality day to day.

**2. Why should the business own data?**

They understand its meaning and risk, and decide its use. Engineers are custodians.

**3. What happens when an owner leaves?**

Ownership by team or role, with a review that reassigns orphaned assets.

## Interview Answers in Depth

**Who should own the customer table?**

**Strong answer:** The business area accountable for customer data, for example customer operations or marketing, as a team role. Engineering is custodian. A steward handles definitions and quality, and the DPO advises on privacy.

**Follow-up: what if several departments use it?** One owner still decides, with others consulted, and shared rules from the council.

**What is the difference between owner, steward and custodian?**

**Strong answer:** Owner decides and is accountable. Steward manages meaning and quality daily. Custodian operates the technology that stores and protects the data.

**Trap:** making the data engineering team the owner of everything.

**How do you keep ownership up to date?**

**Strong answer:** Owners as teams in metadata, routed alerts and requests, quarterly confirmation, and automated detection of orphaned assets.

## Links

- Data Governance Basics
- Data Incidents and Root Cause Analysis
