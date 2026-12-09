# Data Classification

## Summary

Classification labels data by **sensitivity and type**, so the right protection, access and retention follow automatically.

## Key Concepts

| Level (example scheme) | Meaning | Example |
|---|---|---|
| Public | Can be published | Product catalog |
| Internal | Staff only | Sales by region |
| Confidential | Limited group | Customer contact data |
| Restricted | Strict control | Health, card numbers, credentials |

**Data types to recognize**

- Personal data, special category data (health, religion, biometrics)
- Payment card data (PCI DSS), credentials and secrets
- Classify at column level, and the table takes the highest level

## Deep Dive

**Classification is a means, not a goal**

A label is only useful if something happens because of it. Confidential columns are masked for most roles. Restricted data stays in specific regions and accounts, is encrypted with customer keys, logged on every access, and excluded from development environments. Public data can be shared. If labels change nothing, people stop maintaining them.

**Designing the scheme**

Three to five levels that people can remember, defined by impact if disclosed: none, limited, serious, severe. Separately, data types that carry specific rules: personal data, special category data, payment card data, credentials, intellectual property, regulated financial data. A column may be confidential and personal at the same time. Keep level and type as separate tags.

**Discovery methods**

Column names (email, ssn, iban) are cheap but unreliable: a column named notes may contain everything. Pattern matching on samples with validation (Luhn for cards, check digits for IBAN and national IDs) improves precision. Dictionaries for names and cities. Machine learning classifiers for free text. Cloud scanners: Amazon Macie for S3, Google Sensitive Data Protection, built-in scanners in catalogs. Each method has false positives and negatives, so owners confirm results for important assets.

**Measuring the classifier**

Precision: of columns flagged, how many truly are sensitive. Recall: of truly sensitive columns, how many were flagged. For privacy, recall matters more: a missed column is a risk, while a false flag costs some review time. Test on a labeled sample before trusting the scanner.

**Where sensitive data hides**

Free-text fields (support tickets, comments), JSON payloads, logs and error messages, URLs with email as parameter, file names, images and PDFs, and copies in temporary and sandbox areas. Logs are the most common surprise: a debug log printing whole requests leaks everything. Classify and scan these too.

**Propagation**

Labels should flow through lineage: a table derived from a confidential column is confidential unless the column was removed or transformed (hashed with a key, aggregated). Automatic propagation from dbt meta or Unity Catalog tags keeps derived tables protected. Downgrading requires a decision by the owner, for example after aggregation with minimum group sizes.

**Classification over time**

New columns appear daily. Scan on schema change, not once a year. Require classification in the contract or model definition, enforced in CI: a new column without a tag fails the build for tier 1 models.

**Linking to controls**

Tag-based policies: in BigQuery, policy tags on columns with fine-grained reader roles and masking rules. In Lake Formation, LF-Tags grant access by tag expression. In Unity Catalog, tags with attribute-based policies and masks. In Snowflake, tag-based masking policies. The same pattern everywhere: tag once, policy applies to every tagged column.

**Classification under uncertainty**

When unsure, classify higher and let the owner lower it. The cost of over-protection is friction, the cost of under-protection can be a breach.

**Precision and recall of a scanner**

```python
truth = {"email", "phone", "notes", "iban"}
flagged = {"email", "phone", "order_ref"}
tp = len(truth & flagged)
print(round(tp / len(flagged), 2), round(tp / len(truth), 2), sorted(truth - flagged))
```

**Output:** 0.67 0.5 ['iban', 'notes']. Recall is low: two sensitive columns were missed.

**Labels propagate downstream unless removed**

```python
labels = {"crm.email": "confidential", "crm.city": "internal"}
derived = {"mart.contacts": ["crm.email", "crm.city"], "mart.city_counts": ["crm.city"]}
rank = {"public": 0, "internal": 1, "confidential": 2, "restricted": 3}
print({t: max((labels[c] for c in cols), key=rank.get) for t, cols in derived.items()})
```

**Output:** {'mart.contacts': 'confidential', 'mart.city_counts': 'internal'}

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Discover sensitive data | Macie (S3) | Sensitive Data Protection |
| Apply labels | Tags, Lake Formation LF-Tags | Policy tags, labels |

## Examples

**Python: classify by column name and sample**

```python
import re

rules = [("restricted", re.compile(r"^\d{16}$")), ("confidential", re.compile(r"^[^@\s]+@[^@\s]+$"))]
samples = {"card": ["4111111111111111"], "email": ["ana@example.com"], "city": ["Porto"]}
labels = {}
for col, values in samples.items():
    labels[col] = next((lvl for lvl, rx in rules if all(rx.match(v) for v in values)), "internal")
print(labels)
```

**Output:** {'card': 'restricted', 'email': 'confidential', 'city': 'internal'}

**Python: Luhn check reduces false positives**

```python
def luhn(number):
    digits = [int(d) for d in number][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits))
    return total % 10 == 0

print(luhn("4111111111111111"), luhn("1234567812345678"))
```

**Output:** True False. The second number looks like a card but is not valid.

**SQL: table level is the highest column level**

```sql
CREATE TABLE col_labels AS SELECT * FROM (VALUES ('customers', 'name', 2), ('customers', 'card', 3), ('stores', 'city', 1)) AS t(tbl, col, level);
SELECT tbl, MAX(level) AS level FROM col_labels GROUP BY tbl ORDER BY tbl;
```

**Result:** customers 3, stores 1

## Common Pitfalls

- Labels that change nothing in access or protection
- Too many levels that nobody remembers
- Only scanning structured tables, not files and logs
- Classifying once and never again

## Interview Questions

**1. Why classify data?**

So protection, access, retention and monitoring follow the sensitivity automatically.

**2. How do you find sensitive data?**

Column names, patterns with checksums, samples, scanners such as Macie or Sensitive Data Protection, and owner review.

**3. What is special category data?**

Under GDPR: health, biometric, genetic, religion, ethnicity, political opinions, union membership, sex life or orientation.

## Interview Answers in Depth

**How would you find all personal data in a data lake?**

**Strong answer:** Scan with a tool such as Macie or Sensitive Data Protection plus my own rules with checksums, include logs and free text, measure precision and recall on a sample, have owners confirm, tag columns, propagate tags through lineage, and rescan on schema changes.

**Follow-up: what about new data?** Classification required in contracts and model definitions, checked in CI.

**Why separate level and type?**

**Strong answer:** Level drives general protection, type drives specific legal rules such as GDPR or PCI DSS. A column needs both.

**Trap:** a single label like "PII" without levels or actions.

**How do labels become protection?**

**Strong answer:** Tag-based policies in the engine: masking, access by tag, region and key requirements, and alerts on access.

## Links

- PII: Masking, Tokenization, Anonymization
- Privacy and GDPR
