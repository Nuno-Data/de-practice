# Documentation and Exposures

## Summary

Documentation explains **meaning, grain, ownership and use**. Exposures connect dbt resources to dashboards, applications and other consumers.

## Key Concepts

| Item | Document |
|---|---|
| Model | Purpose, grain and owner |
| Column | Meaning and unit |
| Source | Origin and freshness |
| Exposure | Consumer and owner |

- Generated lineage does not replace useful descriptions
- Documentation may reveal sensitive structure, so control publishing

## AWS and GCP

| Publish artifacts | AWS | GCP |
|---|---|---|
| Static files | S3 with controlled access | Cloud Storage with controlled access |
| Catalog integration | Glue or supported tool | Knowledge Catalog or supported tool |

## Examples

**Model: models/daily_sales.sql**

```text
select date '2026-01-01' as sales_date, cast(50 as decimal(10, 2)) as revenue
```

**Documentation and exposure: models/docs.yml**

```text
version: 2
models:
  - name: daily_sales
    description: "{{ doc('daily_sales') }}"
    config:
      meta: {owner: sales-data}
    columns:
      - name: sales_date
        description: Business date of the sale.
      - name: revenue
        description: Paid revenue in EUR.
exposures:
  - name: sales_dashboard
    type: dashboard
    maturity: high
    owner: {name: Sales Analytics, email: sales-data@example.com}
    depends_on:
      - ref('daily_sales')
```

**Long description: models/daily_sales.md**

```text
{% docs daily_sales %}
One row per business date. Revenue includes paid orders only.
{% enddocs %}
```

```text
dbt build
dbt docs generate
dbt ls --resource-type exposure
```

```sql
select * from daily_sales;
```

**Result:** one documented row, and dbt lists the sales_dashboard exposure.

## Common Pitfalls

- Repeating column names as descriptions
- Publishing private metadata publicly
- Forgetting an owner and grain

## Interview Questions

**1. What should model documentation contain?**

Purpose, grain, owner, freshness, rules and important columns.

**2. What is an exposure?**

A declared downstream consumer of dbt resources.

**3. Why document impact?**

To know who is affected by a change.

## Links

- Data Catalogs and Metadata
- Data Lineage
