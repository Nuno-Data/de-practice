# Testing and Linting in CI

## Summary

CI runs **formatters, linters, type checks, unit tests, data tests and security scans** on every change. Each catches a different class of problem before review.

## Key Concepts

| Check | Catches | Python and SQL examples |
|---|---|---|
| Formatter | Style noise in reviews | ruff format, black, sqlfmt |
| Linter | Bugs and bad patterns | ruff, sqlfluff |
| Type checker | Wrong types | mypy, pyright |
| Unit tests | Logic errors | pytest |
| Data tests | Wrong data or model logic | dbt build and unit tests |
| Security scan | Vulnerable packages, secrets | pip-audit, gitleaks |
| Coverage | Untested code | coverage.py |

- Run the same checks locally with pre-commit hooks
- A check that is often ignored should be fixed or removed

## Deep Dive

**The testing pyramid for data**

Many fast unit tests at the bottom (functions, SQL logic on fixtures), fewer integration tests (real engines, connectors), few end-to-end tests (full pipeline on a small dataset), plus data tests that run in production on real data. An inverted pyramid, mostly slow end-to-end tests, gives slow and fragile CI. Data tests in production are a separate layer because they test data, not code.

**Formatters end style debates**

ruff format or black for Python, sqlfmt or sqlfluff fix for SQL. Run them in pre-commit and check in CI. Reviews then focus on logic. Agree once on settings, then never discuss formatting again.

**Linters catch real bugs**

ruff implements hundreds of rules from older tools (pyflakes, pycodestyle, isort, bugbear) and runs very fast. Useful rules: unused imports and variables, bare except, mutable default arguments, shadowed names, f-strings without placeholders, unsafe SQL string formatting. sqlfluff lints SQL with dialects and dbt templating: ambiguous column references, implicit joins, inconsistent keywords, SELECT * in models. Start with a moderate rule set and tighten gradually. Rules that are always ignored should be disabled, not silenced line by line.

**Type checking**

mypy or pyright on Python with type hints catches None errors, wrong argument types and typos in attribute names before running. Pydantic models give runtime validation for data at boundaries. For pipelines with many functions passing DataFrames, typed function signatures with documented schemas help readers more than they help the checker.

**Tests that fit data code**

Unit tests for transformations with small DataFrames or DuckDB fixtures. dbt unit tests for model logic, dbt data tests on the CI build. Contract tests on schemas. Integration tests with Testcontainers for databases or Kafka. Property-based tests for invariants. Snapshot tests that compare outputs with stored expected files, used carefully because they encourage approving changes without thinking.

**Coverage**

Line coverage shows which code ran during tests. Use it to find untested areas, especially error handling, not as a target. A rule like "coverage must not decrease" on changed lines works better than a fixed global percentage. Mutation testing (changing code and checking tests fail) measures test quality, but is slow.

**Security in CI**

Dependency scanning (pip-audit, Dependabot, Renovate updates), secret scanning (gitleaks, push protection), static analysis for security (bandit, CodeQL, Semgrep), container image scanning, and infrastructure code scanning (Checkov, tfsec rules now in Trivy). Treat critical findings as build failures and others as tickets with deadlines.

**Pre-commit**

The pre-commit framework runs formatters and fast linters on staged files before each commit. Developers get feedback in seconds. CI runs the same hooks so nothing depends on local setup. Keep hooks fast, or people bypass them.

**Reporting**

Test reports in JUnit XML shown in the pull request, annotations on lines with lint errors, and coverage diff comments. Good reporting reduces time to understand a failure.

**SQL injection risk a linter flags**

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'ana'), (2, 'rui')) t(id, name)")
user_input = "x' OR '1'='1"
unsafe = con.execute(f"SELECT COUNT(*) FROM users WHERE name = '{user_input}'").fetchone()[0]
safe = con.execute("SELECT COUNT(*) FROM users WHERE name = ?", [user_input]).fetchone()[0]
print(unsafe, safe)
```

**Output:** 2 0. String formatting returns every row, a bound parameter returns none.

**Mutable default argument bug**

```python
def add_row(row, batch=[]):
    batch.append(row)
    return batch

print(add_row(1), add_row(2))
```

**Output:** [1, 2] [1, 2]. The default list is shared between calls, a classic bug that linters report.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Code and image scanning | Inspector (images, Lambda code) | Artifact Analysis (images) |
| Run tests | CodeBuild | Cloud Build |

## Examples

**Python: a tiny linter rule**

```python
import ast

code = "def f(x):\n    try:\n        return 1 / x\n    except:\n        pass\n"
bare = [n.lineno for n in ast.walk(ast.parse(code)) if isinstance(n, ast.ExceptHandler) and n.type is None]
print(bare)
```

**Output:** [4]. A bare except hides every error, which linters report.

**SQL: lint-like check for SELECT star in models**

```python
import re

models = {"stg_orders.sql": "select id, amount from raw.orders", "fct_sales.sql": "select * from stg_orders"}
print([name for name, sql in models.items() if re.search(r"select\s+\*", sql, re.I)])
```

**Output:** ['fct_sales.sql']

**pytest: coverage of edge cases**

```python
import pytest

def safe_ratio(a, b):
    if b == 0:
        return None
    return a / b

@pytest.mark.parametrize("a, b, expected", [(6, 3, 2.0), (1, 0, None), (0, 5, 0.0)])
def test_safe_ratio(a, b, expected):
    assert safe_ratio(a, b) == expected
```

**Result:** 3 passed

## Common Pitfalls

- Formatting arguments in code review
- Linters with every rule turned off
- Coverage targets that reward meaningless tests
- Security warnings left for months

## Interview Questions

**1. Linter or formatter?**

A formatter changes layout. A linter reports suspicious code and errors.

**2. What would CI run for a dbt project?**

sqlfluff or similar lint, dbt parse and compile, dbt build of changed models with tests and unit tests.

**3. Is high coverage enough?**

No. Coverage shows what ran, not whether assertions are meaningful.

## Interview Answers in Depth

**What checks would you put in CI for a Python and dbt data project?**

**Strong answer:** pre-commit with ruff format and lint, sqlfluff for SQL, mypy on library code, pytest unit tests with coverage on changed lines, dbt parse, compile and build of changed models with data and unit tests in a temporary schema, dependency and secret scanning. All in under ten minutes.

**Follow-up: what if lint finds 2,000 issues in an old codebase?** Enable rules for new and changed code first, fix the rest gradually.

**Is 90 percent coverage a good target?**

**Strong answer:** Coverage is a tool to find gaps, not a goal. Meaningful assertions on edge cases matter more. I prefer a rule that changed code is tested.

**Trap:** writing tests that execute code without asserting anything.

**Why run linters in CI if developers run them locally?**

**Strong answer:** Local setups differ and can be skipped. CI is the single source of truth.

## Links

- Testing with pytest
- Unit and Integration Testing for Pipelines
