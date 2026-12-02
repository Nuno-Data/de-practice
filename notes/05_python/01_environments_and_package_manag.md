# Environments and Package Management

## Summary

A virtual environment gives each project **its own packages**. A lock file records exact versions so that other machines can reproduce it.

## Key Concepts

| Tool | Use |
|---|---|
| venv and pip | Built-in environments and standard installer |
| uv | Fast environments, locking and Python versions |
| Poetry | Dependency and package management |
| conda | Python and non-Python packages |

- **pyproject.toml** describes the project and its dependencies
- **Version ranges** describe what is allowed, while a **lock file** records what was resolved
- Keep secrets out of project and lock files

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Python client | boto3 | google-cloud libraries |
| Private packages | CodeArtifact | Artifact Registry |
| Package a function | Lambda layers or containers | Cloud Run containers |

## Examples

**Create an environment (PowerShell)**

```text
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pandas
python -m pip freeze > requirements.txt
```

**The same workflow with uv**

```text
uv init my-project
cd my-project
uv add pandas
uv run python main.py
```

**pyproject.toml**

```text
[project]
name = "sales-pipeline"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["pandas>=2.2,<4"]
```

**Check which environment is running**

```python
import sys

print(sys.prefix != sys.base_prefix)
```

**Output:** True inside a virtual environment, otherwise False

**Check whether a package is installed**

```python
from importlib.metadata import PackageNotFoundError, version

for name in ["pip", "package-that-does-not-exist"]:
    try:
        print(name, bool(version(name)))
    except PackageNotFoundError:
        print(name, False)
```

**Output:** pip True, then False for the missing package

## Common Pitfalls

- Installing project packages globally
- Committing the virtual environment
- Leaving production dependencies unpinned
- Installing a misspelled or untrusted package

## Interview Questions

**1. Why use virtual environments?**

To isolate dependencies and make projects reproducible.

**2. What does a lock file do?**

It records resolved versions, often with hashes.

**3. What belongs in pyproject.toml?**

Project metadata, dependencies, build settings and tool settings.

## Links

- Project Structure and Packaging
- Writing Dockerfiles
