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

## Deep Dive

**Write what the code cannot say**

"customer_id: the ID of the customer" is worthless. "Account that pays. Differs from user_id for company accounts. Null for guest orders before 2024" saves an hour for each reader. Document meaning, exceptions, unit, time zone, grain and history. Leave the rest to the SQL.

**Minimum for a mart**

One line of purpose. One line of grain. Owner. Freshness. Three known limits. Description of keys and metrics. Five minutes of writing. Enforce it with a check that public models have a description, owner and key test.

**doc blocks**

Define net_revenue once in a Markdown doc block and refer to it from 14 columns. A definition copied 14 times will have 4 versions after a year. Column descriptions can be persisted as comments in the warehouse with persist_docs, so analysts see them in their tool. Documentation in the place where people work is read.

**Exposures**

A dashboard, notebook, model or application that uses dbt models: type, owner, URL, depends_on. Benefits: lineage ends with a human, dbt build --select +exposure:board_report builds exactly what it needs, and impact analysis shows who to inform. Keep the list short, the 20 uses that matter, or generate from BI metadata. A manual list of 400 is wrong within a month.

**Meta and groups**

meta holds owner, classification, service level, and tools can read it: alerts to the right channel, masking of columns, cost per owner. Groups define ownership formally and allow private models.

**Automation and language models**

Generated descriptions from column names only repeat the name in longer form. Generation is useful for a draft from SQL and lineage, reviewed by the owner. Wrong documentation is worse than none since it is trusted.

**Docs site**

dbt docs generate makes static files with lineage graph and catalog. Publish behind a login. The manifest contains SQL, names and sometimes sample values in tests: treat it as internal. Very large projects have slow sites, and then a catalog tool is better.

**Lineage for incidents**

Wrong source at 08:00: source+ with exposures gives the list of dashboards and owners, and a message goes to them in five minutes. Prepare that command in the runbook.

**Deprecation**

Model versions with deprecation_date warn users at compile. Mark columns as deprecated in the description, with the replacement, and check usage in query history before deletion.

**Measure**

Percentage of public marts with owner and grain. Number of questions in chat that docs should have answered. The second is the real indicator.

**Which public models are incomplete?**

```python
models = {
    "fct_orders": {"description": "One row per paid order", "owner": "sales", "key_test": True},
    "dim_customer": {"description": "", "owner": "crm", "key_test": True},
    "fct_refunds": {"description": "One row per refund", "owner": None, "key_test": False},
}
print({m: [k for k, v in f.items() if not v] for m, f in models.items() if not all(f.values())})
```

**Output:** {'dim_customer': ['description'], 'fct_refunds': ['owner', 'key_test']}

**Build what one dashboard needs: models/sales.sql**

```text
select 1 as order_id, 20 as net_revenue
```

**Not needed by it: models/unrelated.sql**

```text
select 1 as id
```

**Definition once: models/definitions.md**

```text
{% docs net_revenue %}
Paid amount minus refunds, in EUR, without tax.
{% enddocs %}
```

**Description and exposure: models/sales.yml**

```text
version: 2
models:
  - name: sales
    description: One row per paid order.
    columns:
      - name: net_revenue
        description: "{{ doc('net_revenue') }}"
exposures:
  - name: board_report
    type: dashboard
    owner: {name: Finance, email: finance@example.com}
    depends_on: [ref('sales')]
```

```text
dbt build --select +exposure:board_report
```

```sql
select table_name from information_schema.tables;
```

**Result:** only sales was built.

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

## Interview Answers in Depth

**How do you keep documentation useful?**

**Strong answer:** In the repository beside the code, reviewed in the same change, focused on meaning, grain, units and limits. Shared definitions once. CI requires the minimum for public models, and descriptions are persisted to the warehouse. I check which questions are still asked.

**Trap:** aiming for 100 percent of columns.

**What are exposures and why use them?**

**Strong answer:** Declared consumers of models. They complete lineage, give owners for incidents and allow selecting what a report needs. I maintain critical ones and generate others from BI metadata if possible.

**A column's meaning must change. What do you do?**

**Strong answer:** New column or model version, documented difference, notice to consumers from lineage and query logs, parallel period, removal.

**Follow-up: why not just change it?** Same name with new meaning gives no error and wrong decisions.

## Links

- Data Catalogs and Metadata
- Data Lineage
