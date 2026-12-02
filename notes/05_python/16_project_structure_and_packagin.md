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

## Links

- Environments and Package Management
- Artifacts, Versioning and Releases
