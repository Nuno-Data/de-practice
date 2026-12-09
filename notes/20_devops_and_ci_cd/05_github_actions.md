# GitHub Actions

## Summary

GitHub Actions runs **workflows defined in YAML in .github/workflows**, triggered by events such as push, pull request, schedule or manual dispatch. Jobs run on runners and are built from steps and reusable actions.

## Key Concepts

| Item | Meaning |
|---|---|
| Workflow | YAML file with triggers and jobs |
| Event | push, pull_request, schedule, workflow_dispatch |
| Job | Steps on one runner, parallel by default |
| needs | Order and dependencies between jobs |
| Step | Shell command or an action |
| Matrix | Same job for several versions |
| Environment | Deployment target with protection rules and secrets |
| Secrets and variables | Encrypted values and plain settings |
| OIDC | Short-lived cloud credentials without stored keys |

- Pin third-party actions to a full commit SHA
- Set the minimum permissions for GITHUB_TOKEN

## Deep Dive

**Execution model**

An event (push, pull_request, schedule, workflow_dispatch, release, another workflow) starts matching workflows. Each job gets a fresh runner: a virtual machine hosted by GitHub or a self-hosted machine. Steps in a job share the file system. Jobs are parallel unless linked by needs, and share data only through artifacts, caches or outputs. Concurrency groups cancel or queue overlapping runs, important for deployments.

**Triggers in detail**

pull_request runs on the merge result of the branch with the base. Path filters limit runs to relevant changes. Schedules use cron in UTC and may be delayed under load, so do not use them for precise pipeline timing. workflow_dispatch adds a manual button with inputs, useful for backfills. pull_request_target runs with the base repository's permissions and secrets on code from forks: dangerous if you check out and run the fork's code.

**Security model**

GITHUB_TOKEN is created per run; set permissions at the top to read and grant write only to jobs that need it. Secrets are masked in logs but can still be leaked by code that encodes them. Secrets are not given to workflows from forks by default. Third-party actions run with your token: pin them to a full commit SHA, since tags can be moved by the author or an attacker. Several supply chain incidents happened through compromised popular actions in 2025, which is why pinning is now standard advice.

**OIDC to cloud**

With permissions id-token: write, a job requests a signed token containing claims such as repository, ref and environment. AWS IAM, Google Workload Identity Federation and Azure federated credentials trust it under conditions, and return short-lived cloud credentials. Restrict the trust to the repository and the environment, for example repo:org/data-platform:environment:prod. No long-lived keys stored in GitHub at all.

**Environments**

Named targets such as staging and production with protection rules: required reviewers, wait timers, allowed branches, and their own secrets and variables. A deployment job referencing environment: production pauses for approval and receives production secrets only then.

**Reuse**

Composite actions bundle steps. Reusable workflows (workflow_call) share whole pipelines across repositories, ideal for a platform team providing a standard data project CI. Matrix strategies run variants, with fail-fast and max-parallel controls.

**Caching and artifacts**

Cache dependencies keyed by lock file hash (setup-python has built-in pip cache). Artifacts pass build outputs to later jobs and keep test reports. Caches are for speed and may be evicted, artifacts are outputs.

**Self-hosted runners**

Needed for private network access or special hardware. Risks: persistent state between jobs and access to internal networks. Use ephemeral runners (a fresh one per job) and never attach self-hosted runners to public repositories.

**Data engineering uses**

CI for dbt and Python packages, deployment of DAG bundles, Terraform plan on pull request and apply on merge with approval, scheduled data quality reports, and manual backfill workflows with inputs. Do not use Actions as the production scheduler for heavy pipelines: it lacks retries per task, backfill semantics and observability of an orchestrator.

**Versions to check**

The action versions shown on this page were current majors as I know them. Check the latest release and pin it by SHA.

**OIDC trust condition**

```python
claims = {"repository": "acme/data-platform", "environment": "prod", "ref": "refs/heads/main"}
trust = {"repository": "acme/data-platform", "environment": "prod"}
fork = {**claims, "repository": "someone/data-platform"}
print(all(claims[k] == v for k, v in trust.items()), all(fork[k] == v for k, v in trust.items()))
```

**Output:** True False. Only the expected repository and environment receive cloud credentials.

**Concurrency: one deployment at a time**

```python
queue = ["deploy run 41", "deploy run 42", "deploy run 43"]
cancel_in_progress = False
print(queue[0] if not cancel_in_progress else queue[-1], "runs first, others wait")
```

**Output:** deploy run 41 runs first, others wait. With cancel-in-progress the newest would replace older pull request runs instead.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Keyless authentication | aws-actions/configure-aws-credentials with OIDC role | google-github-actions/auth with Workload Identity Federation |
| Deploy target | S3, ECR, Lambda, MWAA | Cloud Storage, Artifact Registry, Cloud Run |

## Examples

**Workflow: lint and test on pull requests**

```text
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: ${{ matrix.python }}
          cache: pip
      - run: pip install -r requirements.txt
      - run: ruff check .
      - run: pytest -q
```

**Python: expand a matrix**

```python
from itertools import product

matrix = {"python": ["3.12", "3.13"], "db": ["duckdb", "postgres"]}
jobs = [dict(zip(matrix, combo)) for combo in product(*matrix.values())]
print(len(jobs), jobs[0])
```

**Output:** 4 {'python': '3.12', 'db': 'duckdb'}

**Python: job order from needs**

```python
from graphlib import TopologicalSorter

needs = {"lint": [], "test": ["lint"], "build": ["test"], "deploy_staging": ["build"], "deploy_prod": ["deploy_staging"]}
print(list(TopologicalSorter(needs).static_order()))
```

**Output:** ['lint', 'test', 'build', 'deploy_staging', 'deploy_prod']

## Common Pitfalls

- Long-lived cloud keys stored as secrets instead of OIDC
- Actions referenced by moving tags from unknown authors
- Write permissions for every job
- Running untrusted pull request code with secrets

## Interview Questions

**1. How do jobs share results?**

Through artifacts, caches or outputs, because each job has a fresh runner.

**2. How does a workflow deploy to AWS without keys?**

GitHub issues an OIDC token, and an IAM role trusts it for one repository and environment.

**3. How do you protect production deployments?**

Environments with required reviewers, branch rules and environment-scoped secrets.

## Interview Answers in Depth

**How do you deploy from GitHub Actions to AWS or GCP securely?**

**Strong answer:** OIDC federation: the workflow requests an ID token, the cloud trusts it only for our repository and environment, and returns short-lived credentials for a deployment role with least privilege. Production is a GitHub environment with required reviewers. Actions pinned by SHA, token permissions read by default.

**Follow-up: what if a pull request comes from a fork?** It runs without secrets, and we never use pull_request_target to run fork code.

**How do two jobs share a built package?**

**Strong answer:** The build job uploads it as an artifact, the deploy job declares needs on build and downloads it. Each job runs on a fresh runner.

**Would you schedule production pipelines with Actions?**

**Strong answer:** Only light tasks. Real pipelines need an orchestrator with retries, dependencies, backfills and monitoring.

**Trap:** relying on cron schedules being exact.

## Links

- GitLab CI, Azure DevOps and Cloud Build
- Secrets Management
