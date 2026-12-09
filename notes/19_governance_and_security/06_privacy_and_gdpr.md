# Privacy and GDPR

## Summary

The GDPR governs **personal data of people in the EU**. Data engineers implement its principles: lawful basis, minimization, purpose limits, retention limits, security and the rights of individuals.

## Key Concepts

| Principle (Article 5) | Meaning for pipelines |
|---|---|
| Lawfulness, fairness, transparency | A lawful basis exists and is documented |
| Purpose limitation | Use data only for agreed purposes |
| Data minimization | Collect and keep only needed fields |
| Accuracy | Correct wrong data |
| Storage limitation | Delete when no longer needed |
| Integrity and confidentiality | Secure it |
| Accountability | Be able to prove compliance |

**Rights and duties**

- Rights: access (Article 15), rectification (16), erasure (17), restriction (18), portability (20), objection (21)
- Answer requests within one month, extendable by two months in some cases
- Report breaches to the authority within 72 hours when required (Article 33)
- Privacy by design and by default (Article 25), records of processing (30), DPIA for high risk (35)
- Fines up to 20 million euros or 4 percent of worldwide annual turnover, whichever is higher

## Deep Dive

**What counts as personal data**

Any information relating to an identified or identifiable person: name, email, customer ID, IP address, device ID, location, and combinations that identify someone. A customer ID is personal data even without the name, because the company can link it. This broad definition is why most event and customer data in a platform falls under GDPR.

**Lawful basis**

Article 6 lists six: consent, contract, legal obligation, vital interests, public task, legitimate interests. Analytics often relies on legitimate interests after a balancing test, marketing often on consent. For engineers this matters because the basis limits the purposes. Data collected for delivering an order cannot be used for a new purpose such as profiling without checking compatibility. Store the purpose and basis as metadata, so pipelines can filter.

**Consent in pipelines**

When consent is the basis, its withdrawal must stop processing. Store consent state with time and scope, join it in pipelines, and exclude users who withdrew from marketing datasets. A consent table that is days behind is a compliance gap.

**Privacy by design and default**

Article 25. Collect only needed fields, pseudonymize early (keyed tokens in the analytics layer, identity kept in a separate restricted zone), default to the most private setting, limit retention, and restrict access. Engineers implement this in schemas and pipelines, and it is the most practical GDPR answer in an interview.

**Data subject requests**

Access: give a copy of personal data held. Erasure: delete when no other basis requires keeping, such as accounting law. Rectification, restriction, portability, objection. Deadline one month, extendable by two further months for complex cases with notice. To answer at scale you need: an identity graph that maps a person to all their IDs, lineage to every table holding them, and an automated workflow that finds, exports or deletes, and logs the result.

**Erasure in a lakehouse**

Delete or update rows in Delta or Iceberg tables. The old data remains in earlier files until vacuum or snapshot expiry, and in time travel. So deletion is complete only after file cleanup. Batch erasure requests daily to avoid rewriting files constantly, and use deletion vectors or merge-on-read for efficiency. Backups: usually not edited, but expire on schedule, and if restored the deletion list is reapplied. Document this approach, which authorities generally accept when explained.

**International transfers**

Personal data leaving the European Economic Area needs a legal mechanism: adequacy decision (such as the EU-US Data Privacy Framework for certified US companies), standard contractual clauses, or others. For engineers: know where data is stored and processed, including cloud regions, support access and third-party tools.

**Breaches**

A personal data breach must be reported to the authority within 72 hours of becoming aware, unless unlikely to result in risk, and to individuals when high risk. Engineers provide the facts: what data, how many people, since when, which systems. Good audit logs make this possible in hours instead of weeks.

**DPIA**

Data protection impact assessment, required for high-risk processing such as large-scale profiling or special category data. Engineers contribute data flows, retention, security measures and access design.

**Other laws**

California's CCPA and CPRA, Brazil's LGPD, and sector rules. The EU AI Act adds duties for data used in high-risk AI systems. Principles overlap: know what you have, why, where, who accesses it, and delete when no longer needed.

**Exclude users who withdrew consent**

```sql
CREATE TABLE events AS SELECT * FROM (VALUES ('u1', 'view'), ('u2', 'view'), ('u3', 'buy')) AS t(user_id, action);
CREATE TABLE consent AS SELECT * FROM (VALUES ('u1', 'marketing', TRUE), ('u2', 'marketing', FALSE), ('u3', 'marketing', TRUE)) AS t(user_id, purpose, granted);
SELECT e.* FROM events e JOIN consent c ON e.user_id = c.user_id AND c.purpose = 'marketing' AND c.granted ORDER BY e.user_id;
```

**Result:** u1 and u3. User u2 is excluded from the marketing dataset.

**Erasure is complete only after file cleanup**

```python
files = {"f1": {"u7", "u8"}, "f2": {"u9"}}
after_delete = {"f3": {"u8"}, "f2": {"u9"}}
old_files_kept = {**files, **after_delete}
print("u7" in set().union(*after_delete.values()), "u7" in set().union(*old_files_kept.values()))
```

**Output:** False True. The current table has no u7, but the old file still does until vacuum.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Data residency | Region choice, SCPs | Region choice, resource location policy |
| Discover personal data | Macie | Sensitive Data Protection |
| Delete in tables | S3 lifecycle, Iceberg or Delta deletes | BigQuery DML, table expiration |

## Examples

**Python: minimization before storing**

```python
event = {"user_id": "u7", "email": "ana@example.com", "ip": "10.1.2.3", "page": "/shoes", "birth_date": "1990-05-01"}
needed = {"user_id", "page"}
print({k: v for k, v in event.items() if k in needed})
```

**Output:** {'user_id': 'u7', 'page': '/shoes'}

**SQL: find all data of one person (access request)**

```sql
CREATE TABLE customers AS SELECT * FROM (VALUES (7, 'ana@example.com'), (8, 'rui@example.com')) AS t(id, email);
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 7, 30.0), (2, 8, 15.0), (3, 7, 12.0)) AS t(id, customer_id, total);
SELECT 'orders' AS source, COUNT(*) AS rows FROM orders WHERE customer_id = 7 UNION ALL SELECT 'customers', COUNT(*) FROM customers WHERE id = 7;
```

**Result:** orders 2, customers 1

**Python: request deadline**

```python
from datetime import date

received = date(2026, 1, 31)
month = received.month % 12 + 1
year = received.year + (received.month == 12)
import calendar
due = date(year, month, min(received.day, calendar.monthrange(year, month)[1]))
print(due)
```

**Output:** 2026-02-28. One month from the end of January ends on the last day of February.

## Common Pitfalls

- Copying personal data into many uncontrolled places
- Keeping raw data forever "just in case"
- Erasure that misses backups, logs and derived tables
- Treating pseudonymized data as anonymous

## Interview Questions

**1. How does GDPR affect data pipelines?**

Minimize fields, record purposes, protect, limit retention, and support access and erasure requests across all copies.

**2. Is pseudonymized data personal data?**

Yes, if it can be linked back with additional information. Only truly anonymous data is outside GDPR.

**3. How do you handle an erasure request?**

Find the person in all systems by lineage and keys, delete or anonymize, handle backups by expiry, and record the action.

## Interview Answers in Depth

**How do you process erasure requests in a data platform?**

**Strong answer:** An identity map finds all IDs of the person, lineage lists all tables, an automated job deletes or anonymizes in batches, runs vacuum or snapshot expiry within the retention window, handles exports to partners, and logs the result. Backups expire and the deletion list is reapplied on restore. Legal holds and legal obligations are checked first.

**Follow-up: what if accounting law requires keeping invoices?** Keep what the law requires, restricted, and delete the rest.

**Is a hashed email anonymous?**

**Strong answer:** No. It is pseudonymized and still personal data, and a plain hash can be reversed by guessing.

**Trap:** saying hashing makes GDPR not apply.

**What does privacy by design mean for an engineer?**

**Strong answer:** Minimize fields, pseudonymize early, separate identity, restrict access, limit retention, and log access, all by default in the platform.

## Links

- Retention and Deletion
- PII: Masking, Tokenization, Anonymization
