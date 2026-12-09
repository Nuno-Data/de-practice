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

## Deep Dive

**What a notebook is good at, and where it ends**

Exploration, explanation and small orchestration. It is weak at reuse, testing and review. The production pattern: logic in Python modules with functions that take and return data frames, tests with pytest, and a thin notebook or script that reads parameters and calls them. If the interviewer asks "do you use notebooks in production?", answer with that boundary and not with yes or no.

**Hidden state**

Cells may be run in any order, variables survive deletion of their cell, and %pip changes the environment. A notebook that works for its author and fails as a job is the typical result. Before merging: restart, run all, from a clean environment. A job does exactly this each time.

**Sharing code**

%run executes another notebook in the same namespace: names collide and tests are hard. Better: import from files in the Git folder or install a wheel built by CI. A wheel has a version, so production runs 1.4.2 and not "whatever is in the folder".

**Git folders**

A clone in the workspace linked to a remote repository. Each developer has their own, on a branch. Production should not run from a personal folder, since anyone editing changes production. It runs from a bundle deployment or a Git reference with a fixed tag. Conflicts in notebooks are easier if the source format is .py and outputs are not committed.

**Outputs may contain data**

Displayed rows are saved with the notebook. Exported or committed, they become a leak of personal data. Configure not to commit outputs, clear them, and use samples.

**Parameters**

Widgets give input for a run. All values are strings, so convert and validate. A job passes parameters for the date, so rerunning yesterday is the same code with another value. Never calculate "today" inside the logic.

**Environments**

Separate workspaces for development and production, or at least separate catalogs and permissions. Development may read masked production data and write only its own schema. The weakest link is a person with production write rights in an interactive notebook.

**Interactive compute**

Notebook-scoped libraries keep users apart. Restart Python after installing. Pin versions. For serverless, choose an environment version and dependencies, stored with the notebook or bundle.

**Assistants and generated code**

Generated SQL and Python must be reviewed like human code: table names, joins, cost, permissions. An assistant sees metadata and maybe data, so check the policy first.

**Review quality**

Reviewers want: what changes in data, proof from a development run, tests, and rollback. "Looks good" on 400 lines of notebook JSON is not review. Use source format and small changes.

**From notebook to production in one afternoon**

Move logic into functions. Add two tests, with an empty table and a duplicate. Replace paths and dates by parameters. Remove display and collect. Add logging of row counts. Declare it as a job task in a bundle. This list is a good answer when asked how you would take over a data scientist's notebook.

**Validate widget strings early**

```python
from datetime import date

def parse(params):
    run_date = date.fromisoformat(params["run_date"])
    days = int(params.get("lookback_days", "3"))
    if not 0 <= days <= 30:
        raise ValueError("lookback_days must be 0 to 30")
    return run_date, days

print(parse({"run_date": "2026-01-10", "lookback_days": "5"}))
try:
    parse({"run_date": "2026-01-10", "lookback_days": "400"})
except ValueError as e:
    print(e)
```

**Output:** (datetime.date(2026, 1, 10), 5), then the error message

**Logic outside the notebook, with a test**

```python
def latest_per_key(rows):
    best = {}
    for key, version, value in rows:
        if key not in best or version > best[key][0]:
            best[key] = (version, value)
    return {k: v for k, (_, v) in best.items()}

def test_empty():
    assert latest_per_key([]) == {}

def test_out_of_order():
    assert latest_per_key([("a", 2, "new"), ("a", 1, "old")]) == {"a": "new"}
```

**Result:** 2 passed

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

## Interview Answers in Depth

**Should notebooks run in production?**

**Strong answer:** As thin entry points they can. Logic belongs in tested, versioned modules, parameters are explicit, the run is from a clean environment and a fixed version. I avoid %run chains and personal folders.

**Trap:** "never" or "always" without explaining the risk.

**A notebook works interactively but fails as a job. Why?**

**Strong answer:** Hidden state, cell order, missing library, different identity or permissions, different compute mode, parameters as strings, or relative paths. I restart and run all with the job's identity and compute.

**Follow-up: which is most frequent?** Permissions and libraries, because the job is another identity on other compute.

**How do you organize code for a team?**

**Strong answer:** One repository per domain, modules and tests, bundles for resources, branch per change, CI with unit tests and a deployed development run, production only through CI.

## Links

- Project Structure and Packaging
- Git Fundamentals
