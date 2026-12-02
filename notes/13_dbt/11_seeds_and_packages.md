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

## Links

- Environments and Package Management
- Jinja and Macros
