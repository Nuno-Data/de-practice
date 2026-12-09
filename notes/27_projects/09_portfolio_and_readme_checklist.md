# Portfolio and README Checklist

## Goal

A reviewer spends a few minutes on your repository. The README must show in that time **what problem the project solves, how it works, that it runs, and what you learned**. This checklist makes every portfolio project look professional and gives interviewers good questions to ask you.

**A portfolio is ready when**

- Each project has a README that answers what, why, how, results and lessons
- The repository runs with documented commands and passes its tests in CI
- There are no secrets, large data files or generated clutter in the history
- Your GitHub profile pins the best projects and has a short bio

## Architecture

**README structure**

| Section | Content |
|---|---|
| Title and one-line summary | What it does in one sentence |
| Problem and goal | Who needs it and which questions it answers |
| Architecture | Diagram and a short walk-through of the flow |
| Tech stack | Tools and why each was chosen |
| How to run | Prerequisites, setup, run and test commands |
| Data | Source, volume, sample, licence of the data |
| Data quality and tests | What is tested and how |
| Results | Numbers: rows, runtime, cost, screenshots of the dashboard |
| Decisions and trade-offs | What you chose and what you rejected |
| Lessons and next steps | What you would improve |

## Tech Stack

| Practice | Tool |
|---|---|
| Formatting and linting | ruff or black, sqlfluff for SQL |
| Tests | pytest, dbt tests |
| CI | GitHub Actions |
| Diagrams | Mermaid in the README, draw.io, Excalidraw |
| Secret scanning | GitHub secret scanning, gitleaks |
| Dependency pinning | requirements.txt with versions, uv or poetry lock files |

## Steps

1. Write the README sections above with real numbers.
1. Add CI that runs lint and tests on every push.
1. Scan the history for secrets and remove large files.
1. Ask someone to run the project from the README only, and fix what was unclear.
1. Pin the best projects on your GitHub profile and link them from your CV.

**Python: check a README for the required sections**

```python
readme = """# Trips pipeline
Daily pipeline from a transit API to DuckDB.
## Architecture
## How to run
## Tests
## Results
"""
required = ["Architecture", "How to run", "Tests", "Results", "Decisions", "Lessons"]
headings = {line.lstrip("#").strip() for line in readme.splitlines() if line.startswith("## ")}
print([s for s in required if s not in headings])
```

**Output:** ['Decisions', 'Lessons']. The two sections that most portfolios forget, and that interviewers ask about.

**Shell: make sure no secrets or large files are committed**

```bash
git init -q repo && cd repo
printf 'API_KEY=placeholder\n' > .env
printf '.env\n*.duckdb\n' > .gitignore
head -c 3000000 /dev/zero > big.parquet
git add -A && git commit -qm "Initial commit"
git ls-files
git ls-files -z | xargs -0 du -k | awk '$1 > 1024 {print "large file:", $2}'
```

**Output:** .gitignore and big.parquet are tracked, .env is not, and the check prints "large file: big.parquet". Data files belong in object storage or a download script, not in Git.

## Challenges and Lessons

- A README that only says "run main.py" wastes the project
- Screenshots and numbers make results credible
- A committed key stays in Git history: rotate it and rewrite history, not only delete the file
- Quality beats quantity: archive weak repositories or make them private

## Links

- Project Template
- CV, LinkedIn and Portfolio
- Testing and Linting in CI
