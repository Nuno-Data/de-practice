# Auditing and Compliance

## Summary

Auditing records **who did what, when, to which data**. Compliance means proving that controls required by law, contracts and standards exist and work.

## Key Concepts

| Item | Purpose |
|---|---|
| Audit log | Record of access and changes |
| Control | A measure that reduces a risk |
| Evidence | Proof a control worked: logs, tickets, reports |
| Separation of duties | No single person controls a whole process |
| Retention of logs | Long enough for investigations and audits |

**Frameworks you may meet**

- GDPR (privacy), SOX (financial reporting controls), HIPAA (US health), PCI DSS (cards)
- ISO/IEC 27001 (security management), SOC 2 (service organization controls)
- Protect logs from change and from the people they record

## Deep Dive

**What auditors want**

Not promises, but evidence that controls exist and operated during the period. For example: every access to customer data was approved (show tickets), access was reviewed quarterly (show sign-offs), changes to financial pipelines went through review (show pull requests), backups were tested (show restore logs). If evidence is collected continuously by systems, audits become a report. If people collect screenshots the week before, audits become panic.

**What to log in a data platform**

Control plane: changes to permissions, policies, keys, network, and configuration. Data plane: reads and writes of sensitive data, queries with user identity, exports and downloads, shares to external parties. Pipeline events: deployments, job runs, failures, manual reruns, backfills. Admin actions and break-glass use. Cloud services split these: AWS CloudTrail management events are on by default, data events are optional and cost extra; Google Cloud Admin Activity logs are always on, Data Access logs must be enabled for most services. Many teams discover during an incident that data access logging was off.

**Protecting logs**

Logs are evidence and attackers delete them. Send them to a separate account or project with restricted access, make storage immutable (object lock, bucket lock), retain for the required period (often one year or more, longer in finance), and alert on logging being disabled. People being audited must not be able to alter their own logs.

**Using logs**

Detection rules: access to restricted data outside working hours, large exports, permission escalation, access from unusual locations, service accounts used interactively. Investigation: who accessed records of this customer, what changed this table. Query logs in a warehouse or SIEM with retention and search.

**Common frameworks**

GDPR: accountability and records of processing. SOX: controls over financial reporting, including change management and access for systems producing financial numbers, which includes data pipelines feeding them. PCI DSS: cardholder data environment with strict segmentation, logging and key management. HIPAA: US health data safeguards. ISO/IEC 27001: an information security management system with a catalog of controls. SOC 2: an independent report on security, availability, confidentiality and other criteria, common for SaaS vendors. Data engineers usually implement controls and produce evidence, not interpret the law.

**Change management**

For regulated pipelines: every change through version control, reviewed by another person, tested in CI, deployed by automation, with a link from the deployed version to the approved change. Manual production changes are exceptions with tickets. This is separation of duties in practice, and it is also simply good engineering.

**Continuous compliance**

Policy as code checks configurations constantly: encryption on, public access off, logging on, retention set. AWS Config rules, Google Organization Policy and Security Command Center, Azure Policy. Violations create tickets automatically. Compliance dashboards show percentage of compliant resources.

**Records of processing and lineage**

Auditors may ask where personal data flows and for what purpose. A catalog with classification, purpose and lineage answers this quickly. Without it, teams spend weeks interviewing colleagues.

**Logging personal data**

Audit logs themselves may contain personal data (user names, query text with emails). Restrict access and set retention for logs too.

**Evidence of reviewed changes**

```sql
CREATE TABLE deploys AS SELECT * FROM (VALUES ('d1', 'pr-10'), ('d2', NULL), ('d3', 'pr-12')) AS t(deploy_id, pr);
CREATE TABLE prs AS SELECT * FROM (VALUES ('pr-10', 'ana', 'rui'), ('pr-12', 'eva', 'eva')) AS t(pr, author, reviewer);
SELECT d.deploy_id, CASE WHEN p.pr IS NULL THEN 'no review' WHEN p.author = p.reviewer THEN 'self-approved' ELSE 'ok' END AS status FROM deploys d LEFT JOIN prs p USING (pr) ORDER BY d.deploy_id;
```

**Result:** d1 ok, d2 no review, d3 self-approved. Two findings an auditor would raise.

**Unusually large exports**

```python
from statistics import median

exports = {"ana": [200, 180, 220], "rui": [150, 170, 50000]}
print({u: v[-1] for u, v in exports.items() if v[-1] > 10 * median(v[:-1])})
```

**Output:** {'rui': 50000}. Rows exported today compared with the usual amount.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| API audit | CloudTrail | Cloud Audit Logs |
| Data access logs | CloudTrail data events, S3 access logs | Data Access audit logs |
| Compliance reports | Artifact, Audit Manager | Compliance Reports Manager, Assured Workloads |

## Examples

**SQL: who read sensitive tables**

```sql
CREATE TABLE access_log AS SELECT * FROM (VALUES ('ana', 'customers', TIMESTAMP '2026-12-03 10:00'), ('svc_etl', 'customers', TIMESTAMP '2026-12-03 02:00'), ('rui', 'customers', TIMESTAMP '2026-12-03 23:40'), ('rui', 'sales', TIMESTAMP '2026-12-03 11:00')) AS t(usr, tbl, ts);
SELECT usr, ts FROM access_log WHERE tbl = 'customers' AND usr NOT LIKE 'svc_%' AND (hour(ts) < 7 OR hour(ts) > 20);
```

**Result:** rui at 23:40

**Python: separation of duties**

```python
changes = [{"id": 1, "author": "ana", "approver": "rui"}, {"id": 2, "author": "eva", "approver": "eva"}]
print([c["id"] for c in changes if c["author"] == c["approver"]])
```

**Output:** [2]

**Python: tamper evidence with a hash chain**

```python
import hashlib

def chain(entries):
    h, out = "0", []
    for e in entries:
        h = hashlib.sha256((h + e).encode()).hexdigest()[:8]
        out.append(h)
    return out

original = chain(["login ana", "read customers", "logout ana"])
edited = chain(["login ana", "read sales", "logout ana"])
print(original[-1] == edited[-1])
```

**Output:** False. Changing one old entry changes every later hash.

## Common Pitfalls

- Data access logging not enabled
- Logs kept in the same account admins can delete from
- Evidence collected by hand just before the audit
- Compliance treated as a yearly project

## Interview Questions

**1. What should be audited in a data platform?**

Access to sensitive data, permission changes, schema and policy changes, exports and admin actions.

**2. What is separation of duties?**

Splitting critical steps between people, such as author and approver of a production change.

**3. How do you make audits easy?**

Automate controls and evidence collection continuously, and keep logs protected and searchable.

## Interview Answers in Depth

**How would you prepare a data platform for a SOC 2 or ISO 27001 audit?**

**Strong answer:** Map controls to systems: access management with reviews, change management through reviewed pull requests and CI, logging of admin and data access to protected storage, encryption and key management, backups with tested restores, incident response, and vendor management. Automate evidence collection and keep it continuously.

**Follow-up: what is often missing?** Data access logs not enabled, and no evidence of access reviews.

**What would you alert on in audit logs?**

**Strong answer:** Permission changes, logging disabled, key disabling, large exports, restricted data accessed unusually, break-glass use, and service accounts used by people.

**Trap:** collecting logs that nobody looks at.

**Who can delete audit logs?**

**Strong answer:** Nobody in the normal course: they live in a separate account with immutable storage and a retention policy.

## Links

- Monitoring, Security and Certification
- Retention and Deletion
