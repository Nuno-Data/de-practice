# GitLab CI, Azure DevOps and Cloud Build

## Summary

Other common CI-CD systems use the same ideas with different words: **GitLab CI (.gitlab-ci.yml), Azure Pipelines (azure-pipelines.yml) and Google Cloud Build (cloudbuild.yaml)**.

## Key Concepts

| Concept | GitHub Actions | GitLab CI | Azure Pipelines | Cloud Build |
|---|---|---|---|---|
| File | .github/workflows/*.yml | .gitlab-ci.yml | azure-pipelines.yml | cloudbuild.yaml |
| Order | needs | stages, needs | stages, dependsOn | waitFor |
| Unit of work | job, step | job, script | job, step | step (container) |
| Conditions | if | rules | condition | Triggers with filters |
| Reuse | Reusable workflows | include, extends | Templates | Substitutions |
| Protected target | Environment | Environment | Environment with checks | Cloud Deploy approvals |

- Cloud Build runs each step in a container image
- Azure DevOps also offers boards, repos and artifact feeds

## Deep Dive

**Why know more than one**

Job descriptions list GitLab, Azure DevOps or a cloud's native tool as often as GitHub. Interviewers do not expect syntax from memory, but they test whether you can map concepts: if you understand triggers, jobs, dependencies, artifacts, secrets, environments and runners, you can read any of these files in minutes. State this explicitly and show the mapping.

**GitLab CI**

One .gitlab-ci.yml at the root. Jobs belong to stages that run in order, jobs in a stage run in parallel. needs creates a directed graph that lets jobs start before their stage, which speeds pipelines. rules decide whether a job runs (branch, changes to paths, variables), replacing the older only and except. include and extends reuse templates across projects, and CI/CD components provide a catalog of reusable pieces. Artifacts and caches as in GitHub. Environments with protected deployment and approvals. Runners can be GitLab-hosted or your own with Docker or Kubernetes executors. Merge request pipelines and merge trains (GitLab's merge queue). CI/CD variables can be protected (only on protected branches) and masked. GitLab also supports OIDC ID tokens for cloud authentication.

**Azure DevOps**

Azure Pipelines uses YAML with stages, jobs and steps, or the older classic editor. Templates for reuse. Deployment jobs target environments with approvals and checks such as business hours or Azure Monitor alerts. Service connections hold access to Azure, and workload identity federation lets them work without secrets. Variable groups link to Key Vault. Agents are Microsoft-hosted or self-hosted. Azure DevOps also includes Boards, Repos, Test Plans and Artifacts feeds, common in Microsoft-centered companies. Fabric and Databricks projects in Azure often deploy through it.

**Google Cloud Build**

A serverless build service. A cloudbuild.yaml lists steps, each a container image running a command, sharing /workspace. waitFor controls ordering and parallelism. Triggers start builds from repository events through connections to GitHub, GitLab or Bitbucket. Builds run as a service account, so permissions are plain IAM with no keys. Private pools run builds inside your VPC for private resources. Substitutions like $SHORT_SHA and $PROJECT_ID parameterize. Cloud Deploy adds delivery pipelines with promotion, approvals, canary and rollback for Cloud Run and GKE.

**AWS CodeBuild and CodePipeline**

CodeBuild runs buildspec.yml phases (install, pre_build, build, post_build) in containers, optionally in a VPC, with an IAM role. CodePipeline chains source, build, approval and deploy stages. Also common: GitHub Actions or GitLab deploying to AWS by OIDC, with CodeBuild used where VPC access is needed.

**Choosing**

Usually decided by where the code lives and the company's main cloud: GitHub with Actions, GitLab with its CI, Azure DevOps in Microsoft shops, cloud-native builders for private network access and IAM simplicity. Mixed setups are common: GitHub Actions for CI, Cloud Build or CodeBuild for deployment inside the cloud network.

**Same security principles everywhere**

Short-lived identities through OIDC or service identities, protected environments, approval rules, pinned images and templates, least privilege for runners, secrets from a vault, and logs without secrets.

**Mapping concepts across tools**

```python
concepts = {
    "ordering": {"github": "needs", "gitlab": "needs / stages", "azure": "dependsOn", "cloudbuild": "waitFor"},
    "condition": {"github": "if", "gitlab": "rules", "azure": "condition", "cloudbuild": "trigger filters"},
    "approval": {"github": "environment reviewers", "gitlab": "protected environment", "azure": "environment checks", "cloudbuild": "Cloud Deploy approval"},
}
print(concepts["ordering"]["azure"], "|", concepts["approval"]["cloudbuild"])
```

**Output:** dependsOn | Cloud Deploy approval

**Stages and needs: earliest start**

```python
from functools import cache

jobs = {"lint": (2, []), "unit": (5, []), "build": (4, ["unit"]), "docs": (8, []), "deploy": (3, ["build", "lint"])}

@cache
def finish(j):
    minutes, deps = jobs[j]
    return max((finish(d) for d in deps), default=0) + minutes

print(finish("deploy"), max(finish(j) for j in jobs))
```

**Output:** 12 12. With needs, deploy finishes at minute 12 without waiting for docs. Strict stages would wait for the slowest job of each stage.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Native CI-CD | CodeBuild, CodePipeline | Cloud Build, Cloud Deploy |
| Runner in your network | CodeBuild in VPC | Cloud Build private pools |

## Examples

**Python: same pipeline, different syntax**

```python
pipeline = [("lint", []), ("test", ["lint"]), ("deploy", ["test"])]
gitlab = {name: {"stage": name, "needs": deps} for name, deps in pipeline}
cloudbuild = [{"id": name, "waitFor": deps or ["-"]} for name, deps in pipeline]
print(gitlab["deploy"], cloudbuild[0])
```

**Output:** {'stage': 'deploy', 'needs': ['test']} {'id': 'lint', 'waitFor': ['-']}. In Cloud Build, waitFor ["-"] starts a step at once.

**GitLab CI: test and deploy**

```text
stages: [test, deploy]
test:
  stage: test
  image: python:3.13
  script:
    - pip install -r requirements.txt
    - pytest -q
deploy:
  stage: deploy
  script: ./deploy.sh
  environment: production
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
```

**Cloud Build: test then push an image**

```text
steps:
  - id: test
    name: python:3.13
    entrypoint: bash
    args: ["-c", "pip install -r requirements.txt && pytest -q"]
  - id: build
    name: gcr.io/cloud-builders/docker
    args: ["build", "-t", "europe-west1-docker.pkg.dev/$PROJECT_ID/etl/job:$SHORT_SHA", "."]
images: ["europe-west1-docker.pkg.dev/$PROJECT_ID/etl/job:$SHORT_SHA"]
```

**Azure Pipelines: stages**

```text
trigger: [main]
stages:
  - stage: Test
    jobs:
      - job: pytest
        pool: { vmImage: ubuntu-latest }
        steps:
          - script: pip install -r requirements.txt && pytest -q
  - stage: Deploy
    dependsOn: Test
    jobs:
      - deployment: prod
        environment: production
        strategy: { runOnce: { deploy: { steps: [ { script: ./deploy.sh } ] } } }
```

## Common Pitfalls

- Learning syntax instead of concepts
- Different pipelines per team with no shared templates
- Self-hosted runners with broad permissions
- Secrets printed in logs

## Interview Questions

**1. What is common to all CI systems?**

Triggers, jobs or steps, ordering, conditions, artifacts, secrets and protected environments.

**2. Why choose Cloud Build or CodeBuild?**

Native identity, private networking and billing in that cloud.

**3. What are templates for?**

Shared, reviewed pipeline steps reused by many repositories.

## Interview Answers in Depth

**You know GitHub Actions. How would you work in a company using Azure DevOps?**

**Strong answer:** The concepts map directly: triggers, stages and jobs, dependsOn, templates, environments with approvals, service connections with workload identity federation, variable groups from Key Vault. I would start from the existing templates and read a few pipelines.

**Follow-up: what would you check first?** How deployments authenticate and who can approve production.

**Why use Cloud Build when the code is on GitHub?**

**Strong answer:** Builds run as a Google service account with IAM, can use private pools in the VPC, and integrate with Artifact Registry and Cloud Deploy. GitHub can still run CI and trigger it.

**What is a merge train?**

**Strong answer:** GitLab's merge queue: merge requests are tested combined in order before merging, so main stays green.

**Trap:** memorizing syntax without understanding the model.

## Links

- GitHub Actions
- Monitoring, Security and Certification
