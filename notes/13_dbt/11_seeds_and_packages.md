# Seeds and Packages

## Summary

Seeds load small controlled CSV files. Packages reuse macros and tests. Both should be **reviewed, versioned and limited to a clear need**.

## Key Concepts

| Feature | Good use |
|---|---|
| Seed | Small mappings |
| Package | Reusable macros and tests |
| package-lock.yml | Reproducible package versions |

- Seeds are not a large-data ingestion system
- Package code runs with project credentials, so review trusted sources

## Deep Dive

**Seeds are code that looks like data**

A CSV in Git: country names, mapping of old to new status codes, list of test accounts, targets per month. It is reviewed, versioned and tested. A change goes through a pull request. If business people change it every day, it is data, and belongs in an application, a shared sheet with ingestion, or a table.

**Limits that people discover**

Seeds are loaded by inserts in batches, so 100,000 rows are slow and 1 GB is impossible. Git history keeps every version, including a file with personal data someone added by mistake. dbt infers types, therefore the postal code 01234 becomes 1234 and the code NO may be read as a boolean or null in some tools. Set column_types for every code column. This example is worth remembering.

**Testing seeds**

unique and not_null on the key, accepted values, relationships to the source codes: any code in the data that is missing in the mapping must be reported, not dropped by an inner join. Use a left join with an "unmapped" label plus a test with a limit.

**Changing a seed**

dbt seed replaces the contents. When columns change, use --full-refresh for that seed. In state comparison, small seed files are compared by content, while larger ones (above about 1 MB) only by path, so a change may not be detected.

**Packages: borrowed code with your credentials**

A package's macros and hooks run with your connection. Review as for any dependency: who maintains it, how many releases, what its on-run hooks do. Pin versions or ranges and commit package-lock.yml, so that a new release does not change production overnight.

**Useful packages**

dbt_utils (surrogate keys, date spine, generic tests), dbt_expectations-like test packages, audit_helper (compare old and new), codegen (write YAML), dbt_project_evaluator (rules), dbt_artifacts or Elementary (observability). Some community packages change maintainers, so verify the current home.

**Package models**

Vendors publish models for Stripe, Salesforce and others. They save weeks and bring their opinion of grain and names. Read the models before depending, override with your own when needed, and expect upgrades with breaking changes.

**Surrogate key details**

A hash of columns separated by a delimiter, with nulls replaced. Without delimiter ('ab','c') and ('a','bc') collide. dbt_utils handles it. A change in the null handling between versions changes all keys, which breaks incremental tables. A real upgrade accident.

**Private packages**

Shared macros of a company can be a Git package with a tag. Version it, write a changelog. Copying macros among five repositories diverges in a year.

**Fewer is better**

Every package adds parse time, upgrade work and risk. If you use one macro of twelve lines, copy it with the license note.

**Types in a seed: seeds/codes.csv**

```text
code,region
01234,north
00987,south
```

**Force the type: seeds/codes.yml**

```text
version: 2
seeds:
  - name: codes
    config:
      column_types: {code: varchar}
    columns:
      - name: code
        data_tests: [unique, not_null]
```

**Use it and keep unmapped values: models/mapped.sql**

```text
select d.code, coalesce(c.region, 'unmapped') as region
from (values ('01234'), ('55555')) as d(code)
left join {{ ref('codes') }} as c using (code)
```

```text
dbt build
```

```sql
select * from mapped order by code;
select min(code) from codes;
```

**Result:** 01234 north and 55555 unmapped. The leading zeros survive, so the minimum is 00987.

**Why a delimiter matters**

```python
import hashlib
def key(*parts, sep=""):
    return hashlib.md5(sep.join("_null_" if p is None else str(p) for p in parts).encode()).hexdigest()
print(key("ab", "c") == key("a", "bc"), key("ab", "c", sep="-") == key("a", "bc", sep="-"), key("a", None, sep="-") == key("a", "", sep="-"))
```

**Output:** True False False

## AWS and GCP

| Data size | AWS | GCP |
|---|---|---|
| Small mapping | dbt seed | dbt seed |
| Large source | S3 and COPY | Cloud Storage and load job |

## Examples

**Mapping: seeds/country_names.csv**

```text
country_code,country_name
PT,Portugal
ES,Spain
```

**Seed types: seeds/seeds.yml**

```text
version: 2
seeds:
  - name: country_names
    config:
      column_types:
        country_code: varchar(2)
    columns:
      - name: country_code
        data_tests: [unique, not_null]
```

**Use it: models/customers.sql**

```text
select c.id, n.country_name
from (values (1, 'PT'), (2, 'XX')) as c(id, code)
left join {{ ref('country_names') }} as n on n.country_code = c.code
```

```text
dbt build
```

```sql
select * from customers order by id;
```

**Result:** Portugal for 1 and null for the unknown code of 2

**Package file**

```text
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.1.1", "<2.0.0"]
```

Run dbt deps only after reviewing the package and version.

## Common Pitfalls

- Storing sensitive or large data as seeds
- Installing unreviewed packages
- Leaving package versions unlimited

## Interview Questions

**1. When use a seed?**

For small, slow-changing, reviewable reference data.

**2. What is a package?**

A reusable dbt project that supplies resources such as macros and tests.

**3. Why lock versions?**

For repeatable builds.

## Interview Answers in Depth

**When do you use seeds?**

**Strong answer:** Small, rarely changing reference data owned by the team, reviewed in Git, with explicit types and tests. Large data, frequent business edits or personal data do not belong there.

**Trap:** loading a 2 GB CSV as a seed.

**How do you manage package risk?**

**Strong answer:** Few, pinned, with a lock file, reviewed hooks, upgrades in CI with compiled SQL and key comparison. The job identity has least privilege.

**Follow-up: an upgrade changed surrogate keys. What now?** Roll back, then plan a coordinated rebuild of affected tables.

**A code has no match in the mapping. What should happen?**

**Strong answer:** Keep the row as unmapped, count it, warn above a limit, and tell the owner. An inner join would silently lose revenue.

## Links

- Environments and Package Management
- Jinja and Macros
