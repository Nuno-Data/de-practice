# Workspaces, Notebooks and Git Folders

## Summary

Notebooks support exploration and production entry points. **Git folders** connect work to version control, while reusable logic should live in files and packages.

## Key Concepts

| Item | Good use |
|---|---|
| Notebook | Exploration and readable workflow |
| Python file | Reusable logic |
| SQL file | Version-controlled query |
| Git folder | Branches and commits |
| Widget | Notebook parameter |

- Cell order can create hidden state
- Keep secrets and large data out of Git

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Source control | GitHub or supported provider | GitHub or supported provider |
| Secrets | Databricks secrets or cloud-backed options | Databricks secrets or cloud-backed options |

## Examples

**Python: keep business logic testable**

```python
def clean(rows):
    return [{"id": row["id"], "city": row["city"].strip().title()} for row in rows if row.get("city")]

print(clean([{"id": 1, "city": " porto "}, {"id": 2, "city": None}]))
```

**Output:** [{'id': 1, 'city': 'Porto'}]

**Python: detect hidden cell-order dependencies (simulation)**

```python
cells = [("print_total", {"total"}, set()), ("load_total", set(), {"total"})]
available, missing = set(), []
for name, needs, creates in cells:
    if needs - available:
        missing.append((name, sorted(needs - available)))
    available |= creates
print(missing)
```

**Output:** print_total runs before total exists.

**Databricks widget**

```text
dbutils.widgets.text("run_date", "2026-01-01")
run_date = dbutils.widgets.get("run_date")
print(run_date)
```

## Common Pitfalls

- Depending on manual cell order
- Putting all business logic in one notebook
- Storing credentials in cells

## Interview Questions

**1. Are notebooks suitable for production?**

They can be entry points when parameters, dependencies, tests and version control are clear.

**2. What is a Git folder?**

A workspace connection to a Git repository.

**3. How do you avoid hidden state?**

Restart and run in order, use parameters and move logic into tested modules.

## Links

- Project Structure and Packaging
- Git Fundamentals
