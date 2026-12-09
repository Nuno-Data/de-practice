# PII: Masking, Tokenization, Anonymization

## Summary

Techniques to **reduce exposure of personal data**: masking hides values, tokenization and hashing replace them, encryption protects them, and anonymization removes the link to a person.

## Key Concepts

| Technique | Reversible | Keeps joins | Typical use |
|---|---|---|---|
| Static masking | No | No | Test data |
| Dynamic masking | View only | Yes for privileged | Analysts see partial values |
| Tokenization (vault) | Yes, with vault | Yes | Card numbers, IDs |
| Keyed hashing (HMAC) | No | Yes | Pseudonymous join keys |
| Encryption | Yes, with key | No | Storage and transport |
| Generalization | No | Partly | Age bands, region instead of address |
| Anonymization | No | No | Open data, statistics |

- Hashing an email without a secret key is easy to reverse by guessing
- Pseudonymized data is still personal data

## Deep Dive

**Choose by what the consumer needs**

Ask three questions. Does anyone need the real value later? Then reversible: tokenization or encryption. Do consumers need to join or count distinct people? Then deterministic: keyed hash or deterministic token. Do they only need statistics? Then aggregate or anonymize. The answer differs per use, so one dataset may be published in several forms.

**Masking**

Static masking changes the stored data, typically for test environments: names replaced by fake names, emails by generated ones, keeping format so applications work. Dynamic masking leaves data intact and changes what a query returns based on the user, as in BigQuery data masking, Snowflake masking policies, Unity Catalog column masks or Redshift dynamic masking. Dynamic masking is a display control: a user who can run arbitrary queries may infer values through filters (WHERE email LIKE 'a%'), so it reduces casual exposure rather than guaranteeing secrecy.

**Tokenization**

A token service replaces the value with a random token and keeps the mapping in a protected vault. Only authorized services detokenize. Payment systems use this to keep card numbers out of most systems, which shrinks the PCI DSS scope. Vaultless tokenization uses format-preserving encryption instead of a table. Risks: the vault is a critical target and a dependency for every detokenization.

**Keyed hashing**

HMAC with a secret key gives the same output for the same input, so joins work across tables, but without the key nobody can compute hashes of guesses. Normalize first (lowercase, trim) or the same email gives different tokens. Rotate keys carefully: a new key breaks joins with old tokens, so plan versioning. Destroying the key makes the tokens unlinkable to new data, but existing token tables remain pseudonymous data if any other link exists.

**Encryption**

Column or field encryption with a key service. Reversible for key holders. Randomized encryption hides equality, so no joins. Deterministic encryption allows equality joins but leaks which values are equal. Client-side encryption keeps plaintext away from the platform entirely.

**Anonymization is hard**

Removing names is not anonymization. Famous studies showed that zip code, birth date and gender identify most of a population. Techniques: generalization (age bands, region), suppression (remove rare records), k-anonymity (each combination of quasi-identifiers appears at least k times), l-diversity and t-closeness (sensitive values vary within groups), and differential privacy (add calibrated noise to results so one person's presence changes outputs only slightly). Differential privacy is used by census bureaus and is available in some platforms, such as BigQuery's differential privacy clauses.

**Aggregation thresholds**

Publishing counts is safer, but small groups reveal individuals: "1 employee in department X earns over 100,000". Apply minimum group sizes, such as suppressing cells under 10, and watch for differencing: two totals that differ by one person reveal that person.

**Test data**

Prefer synthetic data generated from schemas and distributions, or masked copies with consistent fake values. Never copy production personal data to development, where access is broader and logging weaker.

**Where to apply**

Pseudonymize at ingestion into the analytics layer, keep a restricted identity zone with the mapping, give most users only tokens, and allow re-identification through an approved, logged process. This architecture answers most privacy design questions.

**k-anonymity check**

```sql
CREATE TABLE people AS SELECT * FROM (VALUES ('20-29', '40', 'flu'), ('20-29', '40', 'cold'), ('30-39', '41', 'flu'), ('30-39', '41', 'asthma'), ('60-69', '45', 'diabetes')) AS t(age_band, area, diagnosis);
SELECT age_band, area, COUNT(*) AS k FROM people GROUP BY age_band, area HAVING COUNT(*) < 2;
```

**Result:** 60-69 in area 45 with k = 1. That person is identifiable, so generalize more or suppress.

**Normalize before keyed hashing**

```python
import hmac, hashlib

key = b"from-secret-manager"
token = lambda e: hmac.new(key, e.strip().lower().encode(), hashlib.sha256).hexdigest()[:10]
raw = lambda e: hmac.new(key, e.encode(), hashlib.sha256).hexdigest()[:10]
print(raw("Ana@Example.com ") == raw("ana@example.com"), token("Ana@Example.com ") == token("ana@example.com"))
```

**Output:** False True. Without normalization the same person gets two tokens and joins fail.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Masking | Redshift dynamic data masking, Lake Formation cell filters | BigQuery data masking with policy tags |
| De-identification | Glue sensitive data detection | Sensitive Data Protection de-identify |
| Keys | KMS | Cloud KMS |

## Examples

**Python: partial masking**

```python
def mask_email(email):
    name, domain = email.split("@")
    return name[0] + "***@" + domain

print(mask_email("ana.silva@example.com"))
```

**Output:** a***@example.com

**Python: plain hash or keyed hash**

```python
import hashlib, hmac

email = "ana@example.com"
plain = hashlib.sha256(email.encode()).hexdigest()[:12]
guesses = {hashlib.sha256(g.encode()).hexdigest()[:12]: g for g in ["rui@example.com", "ana@example.com"]}
keyed = hmac.new(b"secret-from-vault", email.encode(), hashlib.sha256).hexdigest()[:12]
print(guesses.get(plain), keyed in guesses)
```

**Output:** ana@example.com False. A guessed list reverses a plain hash, a keyed hash resists it.

**Python: generalization**

```python
people = [{"age": 23, "postcode": "4050-123"}, {"age": 37, "postcode": "4100-321"}]
print([{"age_band": f"{p['age'] // 10 * 10}-{p['age'] // 10 * 10 + 9}", "area": p["postcode"][:2]} for p in people])
```

**Output:** [{'age_band': '20-29', 'area': '40'}, {'age_band': '30-39', 'area': '41'}]

## Common Pitfalls

- Unsalted hashes of emails or phone numbers
- Masking in the report but not in exports
- Assuming removing names makes data anonymous
- Test environments with real personal data

## Interview Questions

**1. Masking or tokenization?**

Masking hides values for display. Tokenization replaces values with tokens that authorized systems can map back.

**2. Why use HMAC instead of SHA-256 for join keys?**

Without a secret key, anyone can hash candidate values and find matches.

**3. When is data anonymous?**

When no one can reasonably identify a person, also by combining with other data.

## Interview Answers in Depth

**Analysts need to count unique customers and join across tables, but must not see emails. What do you do?**

**Strong answer:** Replace email with a keyed hash (HMAC) after normalization at ingestion, keep the key in a secret manager, keep the mapping in a restricted zone, and give analysts only the token. Re-identification goes through an approved, logged process.

**Follow-up: why not SHA-256?** Anyone can hash a list of emails and match. The secret key prevents that.

**Is dynamic masking enough to protect salaries?**

**Strong answer:** It reduces exposure, but users who query freely can infer values with filters and aggregates. For strong protection, remove access to the column or the rows, and use aggregates with minimum group sizes.

**Trap:** treating masking as encryption.

**How do you check that a dataset is anonymous?**

**Strong answer:** Identify quasi-identifiers, check k-anonymity and diversity of sensitive values, consider linkage with other data, suppress small groups or use differential privacy, and document the assessment.

## Links

- Privacy and GDPR
- Encryption and Key Management
