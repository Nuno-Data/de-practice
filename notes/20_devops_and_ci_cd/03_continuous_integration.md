# Continuous Integration

## Summary

Continuous integration means **merging small changes often into the main branch, each one built and tested automatically**. A broken main branch is fixed first.

## Key Concepts

| Practice | Why |
|---|---|
| Trunk-based or short-lived branches | Small merges, few conflicts |
| Pull request checks | Lint, tests, build before merge |
| Fast pipeline | Feedback in minutes keeps developers in flow |
| Required checks | Main cannot receive unchecked code |
| Reproducible builds | Pinned versions and lock files |
| Caching | Faster installs and builds |

- Keep the main branch always releasable
- Fail fast: cheap checks first

## Deep Dive

**The original meaning**

Continuous integration originally meant every developer integrates their work into the shared mainline at least daily. The build server is only the tool. A team with long-lived feature branches and a CI server is not doing continuous integration: they integrate rarely and pay with large merges and conflicts. Saying this distinction impresses interviewers.

**Trunk-based development**

Everyone works on short branches (hours to a day or two) merged to main after review and checks. Incomplete features are hidden behind flags. Release branches, if any, are cut from main. Compared with GitFlow (develop, feature, release, hotfix branches), trunk-based gives smaller merges and faster feedback. GitFlow fits software shipped in versions to customers, less so continuously deployed services and pipelines.

**What a CI pipeline runs**

Checkout, set up the runtime with pinned versions, restore caches, install dependencies from a lock file, format check, lint, type check, unit tests, build the artifact, integration tests, security scans, and publish results. For data projects add: dbt parse and compile, model tests on CI schema, data diff on key models, contract checks. Fail fast: order by cost and likelihood of failure.

**Speed matters**

If CI takes 40 minutes, developers switch tasks, batch changes and merge less. Aim for under 10 minutes for the pull request path. Techniques: caching dependencies keyed by lock file hash, parallel jobs, test selection (only tests affected by the change), slim builds of changed models, smaller fixtures, faster runners. Move slow suites (full integration, load tests) to merge or nightly pipelines, but keep them.

**Reproducible builds**

Lock files (uv.lock, poetry.lock, requirements with hashes) pin every dependency. Pin the runtime version and container images by digest. Pin CI actions or templates. Without this, the same commit builds differently next week, and "works on my machine" becomes "worked yesterday".

**Branch protection**

Main requires pull requests, passing checks, at least one review, and up-to-date branches or a merge queue. A merge queue tests each change combined with those ahead of it, so main never breaks from two individually-green changes that conflict. Code owners files route reviews to the right people.

**Flaky tests**

A test that fails sometimes without a code change destroys trust: people rerun until green and then ignore real failures. Causes: time and time zones, ordering, shared state, network calls, race conditions, random data without seed. Track flakiness, quarantine flaky tests with an owner and deadline, fix the cause.

**Main is always green**

If main breaks, fixing it is the team's top priority, or the change is reverted immediately. Every minute main is red, others either cannot merge or merge onto broken code.

**Monorepo or many repositories**

Monorepos make cross-project changes atomic and share tooling, but need CI that builds only affected parts. Many repositories give independence but require versioned interfaces. Both work. The CI design follows the choice.

**Test selection by changed files**

```python
changed = {"src/etl/orders.py", "docs/readme.md"}
tests_for = {"src/etl/orders.py": ["tests/test_orders.py"], "src/etl/stock.py": ["tests/test_stock.py"]}
selected = sorted({t for f in changed for t in tests_for.get(f, [])})
print(selected if not any(f.endswith(("requirements.txt", "uv.lock")) for f in changed) else "all tests")
```

**Output:** ['tests/test_orders.py']. A dependency change would run everything.

**Merge queue: two green changes can break main**

```python
main = {"rate": 0.23}
pr_a = lambda c: {**c, "rate": c["rate"] * 100}
pr_b = lambda c: {**c, "net": round(100 / (1 + c["rate"]), 2)}
print(pr_b(main)["net"], pr_b(pr_a(main))["net"])
```

**Output:** 81.3 4.17. Each change passed alone, combined they give a wrong number. A merge queue tests them together.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Build service | CodeBuild | Cloud Build |
| Artifact storage | CodeArtifact, ECR | Artifact Registry |

## Examples

**Python: run cheap checks first**

```python
checks = [("unit tests", 120, 0.10), ("lint", 10, 0.30), ("integration", 600, 0.05), ("format", 5, 0.20)]
print([name for name, seconds, fail_rate in sorted(checks, key=lambda c: c[1] / c[2])])
```

**Output:** ['format', 'lint', 'unit tests', 'integration']. Ordered by seconds per expected failure found.

**Python: cache key from the lock file**

```python
import hashlib

lock = "duckdb==2.0.1\npandas==3.1.2\n"
print("pip-" + hashlib.sha256(lock.encode()).hexdigest()[:12])
```

**Output:** pip-978f4ba0c7cd. The cache is reused until the lock file changes.

**pytest: a test CI runs on every pull request**

```python
def to_cents(amount: str) -> int:
    euros, _, cents = amount.partition(".")
    return int(euros) * 100 + int((cents + "00")[:2])

def test_to_cents():
    assert to_cents("12.5") == 1250
    assert to_cents("3") == 300
```

**Result:** 1 passed

## Common Pitfalls

- Long-lived branches merged once a month
- A 45-minute pipeline that people skip
- Flaky tests that are rerun until green
- Unpinned dependencies that change builds silently

## Interview Questions

**1. What is continuous integration?**

Integrating small changes often into main, with automatic build and tests on each change.

**2. How do you keep CI fast?**

Cheap checks first, caching, parallel jobs, test only what changed, and move slow suites to later stages.

**3. What do you do with a flaky test?**

Quarantine it with an owner and fix the cause, rather than retrying until it passes.

## Interview Answers in Depth

**What happens in your CI pipeline when you open a pull request?**

**Strong answer:** Formatting and lint, type checks, unit tests, build, then for the dbt project a build of changed models and children in a temporary schema with tests and a data diff against production, plus dependency and secret scans. It finishes in about ten minutes, and the pull request cannot merge until it passes and is reviewed.

**Follow-up: how do you make it faster?** Caching by lock file, parallel jobs, slim CI, test selection.

**What is the difference between CI and having a build server?**

**Strong answer:** CI is the practice of integrating small changes often into main. The build server only automates checks. Long-lived branches with a build server are not CI.

**Trap:** describing GitFlow with month-long branches as continuous integration.

**How do you handle flaky tests?**

**Strong answer:** Measure, quarantine with an owner, fix causes such as time, order or network dependencies, and never normalize rerunning.

## Links

- Testing and Linting in CI
- Pull Requests and Code Review
