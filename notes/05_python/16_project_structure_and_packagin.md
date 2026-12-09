# Project Structure and Packaging

## Summary

A clear project separates **business logic, input and output, configuration and entry points**. Packaging makes the same code testable and deployable.

## Key Concepts

| Path | Purpose |
|---|---|
| src/package | Importable code |
| tests | Automated tests |
| pyproject.toml | Metadata and dependencies |
| README.md | Purpose and instructions |
| Lock file | Reproducible dependencies |

- The **src layout** helps tests use the installed package
- Wheels are built packages ready to install
- Configuration should come from controlled sources, with secrets stored separately

## Deep Dive

**Structure is communication**

A new colleague should find where data enters, where business rules live, how to run it and how to test it, within ten minutes. Structure is also a set of allowed dependencies: which code may know about which. When everything can import everything, a change anywhere can break anything.

**Separate what changes for different reasons**

- Business rules change when the business changes
- Input and output change when systems change
- Configuration changes by environment
- Orchestration changes with schedules

If one file contains all four, each change risks the others. A simple arrangement: domain functions without I/O, adapters for systems, a thin application that connects them, and an entry point.

**Dependencies point inward**

The core should not import boto3 or Airflow. Adapters import the core, never the opposite. Then the core can be tested without the cloud, run in a notebook and moved to another platform. This one rule gives most of the benefit of elaborate architectures.

**Why the src layout**

With code in the repository root, tests may import the local folder by accident rather than the installed package, so a missing file in the package is found only after release. With src, the package must be installed to be imported, so tests check what users will get.

**Import without surprises**

Importing a module should define things, not do things. No connection, no file read, no logging configuration, no network at import. Put work in functions and start it from main. This matters for tests, for Airflow parsing, for process pools and for documentation tools.

**Configuration**

Code is the same in every environment, and configuration differs. Read it once, validate it into an object, and pass it. Precedence should be clear: defaults, file, environment, command line. Never place secrets in the repository, not even encrypted without a process. Never branch on if env == "prod" throughout the code: let configuration carry the difference.

**Entry points**

A command with arguments, such as sales-pipeline run --date 2026-01-01, works for people, CI, containers and orchestrators. It should have a meaningful exit code, help text, a dry run, and no interactive prompts. The same command with the same arguments should have the same effect.

**Packaging**

Build a wheel once, test it, and deploy that same artifact everywhere. Rebuilding for production means deploying something untested. Version it, tag it with the commit, and record the version in run metadata. For libraries used by others, follow semantic versioning and keep a change log.

**Notebooks**

They are excellent for exploring and explaining. They are weak for production because of hidden state, difficult review and difficult testing. A healthy path: explore in a notebook, move functions to modules with tests, and keep the notebook as a thin client. If notebooks run in production, make them parameterized, run top to bottom, and keep logic in packages.

**Monorepo or many repositories?**

Together: shared changes in one review, consistent tooling, but more coupling and larger CI. Apart: independence and clear ownership, but version coordination. Choose by team boundaries and how frequently changes cross them.

**Quality gates**

Formatter, linter, type checker, tests, dependency and secret scanning, run automatically. Automate the arguments about style so that reviews discuss behavior. Pre-commit hooks help, but CI is the authority.

**README**

Purpose, how to run locally, how to test, configuration, deployment, ownership, and where to look when it fails. If someone needs you to explain how to start, the README is incomplete.

**A core that knows nothing about the world**

```python
def daily_revenue(orders):
    totals = {}
    for o in orders:
        if o["status"] == "paid":
            totals[o["day"]] = totals.get(o["day"], 0) + o["total"]
    return totals

def run(read, write, day):
    result = daily_revenue(read(day))
    write(day, result)
    return result

store = {}
orders = [{"day": "d1", "status": "paid", "total": 5}, {"day": "d1", "status": "new", "total": 9}]
print(run(lambda d: orders, store.__setitem__, "d1"), store)
```

**Output:** {'d1': 5} {'d1': {'d1': 5}}. The same run function works with S3, a database or this in-memory fake.

## AWS and GCP

| Deployment | AWS | GCP |
|---|---|---|
| Container registry | ECR | Artifact Registry |
| Container job | ECS, AWS Batch | Cloud Run jobs |
| Function | Lambda | Cloud Run functions |
| Configuration and secrets | Parameter Store, Secrets Manager | Parameter Manager, Secret Manager |

## Examples

**Project layout**

```text
sales-pipeline/
    pyproject.toml
    README.md
    src/
        sales_pipeline/
            __init__.py
            cli.py
            extract.py
            transform.py
            load.py
    tests/
        test_transform.py
```

**pyproject.toml with a command**

```text
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "sales-pipeline"
version = "0.1.0"
requires-python = ">=3.11"

[project.scripts]
sales-pipeline = "sales_pipeline.cli:main"
```

**A testable command-line entry point**

```python
import argparse

def main(arguments=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    parser.add_argument("--dry-run", action="store_true")
    options = parser.parse_args(arguments)
    print(options.date, options.dry_run)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(["--date", "2026-01-01", "--dry-run"]))
```

**Output:** 2026-01-01 True. Real commands would call main() without fixed arguments.

**Fail early on bad configuration**

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    batch_size: int

    @classmethod
    def from_mapping(cls, values):
        size = int(values.get("BATCH_SIZE", "100"))
        if size <= 0:
            raise ValueError("BATCH_SIZE must be positive")
        return cls(size)

print(Settings.from_mapping({"BATCH_SIZE": "50"}))
```

**Output:** Settings(batch_size=50)

**Keep the transformation pure**

```python
def transform(rows):
    return [{"id": row["id"], "city": row["city"].strip().title()} for row in rows]

source = [{"id": 1, "city": " porto "}]
print(transform(source), source)
```

**Output:** Porto is cleaned in the result, while the source remains unchanged.

**Container**

```text
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
USER nobody
CMD ["sales-pipeline"]
```

## Common Pitfalls

- Running network or database work during import
- Putting all logic in a notebook
- Hardcoding environments and secrets
- Having no repeatable build

## Interview Questions

**1. Why use a src layout?**

To separate source from project files and catch packaging mistakes in tests.

**2. How do you make a pipeline testable?**

Keep transformations pure and put external work behind small interfaces.

**3. What is a wheel?**

A built Python distribution that installers can use directly.

## Interview Answers in Depth

**How do you structure a Python data project?**

**Strong answer:** A package under src with pure business logic, adapters for external systems, validated configuration, a command-line entry point, tests mirroring the structure, pyproject with a lock file, CI and a README. Dependencies point toward the core. Airflow or notebooks call the package, and contain no logic.

**Follow-up: how do you deploy it?** Build one versioned artifact or image, test it, promote the same one through environments with different configuration.

**Trap:** describing folders without the reason for them.

**How do you move a notebook to production?**

**Strong answer:** I identify inputs, outputs and parameters, extract functions, add tests with small data, remove hidden state, add validation and logging, create an entry point, and compare results with the notebook on the same data. Then schedule it with monitoring.

**Where do secrets and configuration belong?**

**Strong answer:** Configuration in environment or files per environment, validated at start. Secrets in a secret manager or injected identity, never in the repository, image or logs. If one leaks, I rotate it first, then clean up.

## Links

- Environments and Package Management
- Artifacts, Versioning and Releases
