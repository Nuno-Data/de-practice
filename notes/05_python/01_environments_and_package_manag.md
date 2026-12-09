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

## Deep Dive

**The problem is not installing, it is agreeing**

Installing a package is one command. The hard part is making your laptop, your colleague's laptop, the CI server and production run the same code with the same dependencies, today and in a year. A project depends on perhaps 10 packages that you chose and 80 that they chose. Any of these can change tomorrow. Environments isolate. Lock files agree.

**What an environment really is**

A virtual environment is a folder with its own place for packages and a Python executable that looks there first. Activating it only changes which python is found first on your path. That is why calling the environment's python directly works without activation, and why a script run by a scheduler, which never activates anything, uses the wrong packages. In services, use the full path to the interpreter.

**Ranges for intent, locks for reality**

In pyproject.toml you state intent: pandas 2.2 or newer, below 4. The resolver finds a combination in which every package's requirements are satisfied. The lock file records that exact combination, usually with hashes. Applications should commit the lock and install from it. Libraries should declare wide ranges, because they must coexist with other libraries. Pinning exact versions in a library causes conflicts for its users.

**Why dependency conflicts happen**

Package A needs numpy below 2, package B needs numpy 2 or above. Python can import only one version of a package in a process, so there may be no solution. The options are to upgrade A, replace it, or separate the code into two environments or services. Knowing that there may genuinely be no solution saves hours of trial and error.

**Wheels, source builds and platforms**

A wheel is a built package, specific to a Python version and platform if it contains compiled code. If no wheel matches, pip tries to build from source, which needs compilers and runs the package's build code. That is why an install works on a laptop and fails in a small Linux image. Use images and Python versions for which wheels exist, and prefer wheels only in production.

**Security**

Installing a package can execute code, and importing it certainly does. Attackers publish names similar to popular packages, or a public package with the name of your private one. Protect yourself with lock files and hashes, a private index configured so that public packages cannot replace internal names, reviewed upgrades, vulnerability scanning, and fewer dependencies. An unused dependency is a risk with no benefit.

**Python version is part of the environment**

Syntax, standard library and performance change between versions. Spark, Airflow and cloud runtimes support only certain ones. Set requires-python, test on the version that production uses, and upgrade before the end of support rather than after.

**Containers complete the picture**

A lock file fixes Python packages, but not system libraries, certificates or time zones. A container image fixes those too. Pin the base image by digest for strict reproducibility, install dependencies in a layer before copying code so builds are cached, and rebuild regularly for security updates. Reproducible and never updated is not a virtue.

**A practical workflow**

1. Create the environment with the production Python version
1. Declare direct dependencies with sensible ranges
1. Lock, commit, and install from the lock everywhere
1. Upgrade on purpose, in a small change, with tests
1. Remove what you do not import

**Two versions cannot live together**

```python
def compatible(requirements, candidates):
    return [v for v in candidates if all(low <= v < high for low, high in requirements)]

print(compatible([(1, 3), (2, 4)], [1, 2, 3]))
print(compatible([(1, 2), (2, 4)], [1, 2, 3]))
```

**Output:** [2], then []. The second set of requirements has no solution, however often you reinstall.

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

## Interview Answers in Depth

**It works on my machine but not in production. What do you check?**

**Strong answer:** Python version, installed package versions against the lock, operating system and architecture, system libraries, environment variables and secrets, working directory, time zone and locale, file permissions, and data size. I reproduce it in the production image. Then I close the gap with a lock file and a container so it cannot return.

**Trap:** reinstalling packages until it works.

**requirements.txt, pyproject.toml and a lock file: what is each for?**

**Strong answer:** pyproject declares the project and its direct dependencies with ranges. A lock file records the full resolved set for reproducible installs. requirements.txt can play either role, and pip freeze output is a simple lock without separation between direct and indirect packages. I keep intent and lock separate.

**How do you upgrade dependencies safely?**

**Strong answer:** In small, regular steps: read the changes, update the lock, run unit and integration tests, compare outputs of critical pipelines on fixed data, release gradually, and keep the previous lock for rollback. Security fixes get priority.

## Links

- Project Structure and Packaging
- Writing Dockerfiles
