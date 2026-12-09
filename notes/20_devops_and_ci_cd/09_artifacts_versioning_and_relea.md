# Artifacts, Versioning and Releases

## Summary

An artifact is **the built, versioned output that gets deployed**: a Python wheel, a container image, a dbt project bundle, a JAR. Versioning and release notes make changes traceable and reversible.

## Key Concepts

| Item | Meaning |
|---|---|
| Artifact | Immutable build output |
| Registry | Stores artifacts: PyPI-style, container, Maven |
| Semantic versioning | MAJOR.MINOR.PATCH |
| Tag | Git reference to the released commit |
| Lock file | Exact dependency versions |
| Changelog | Human summary of changes |
| Provenance | Proof of how and from what it was built |

- MAJOR for breaking changes, MINOR for new compatible features, PATCH for fixes
- Never change an artifact after release: publish a new version

## Deep Dive

**What gets built for data projects**

Python libraries and jobs as wheels. Containers for jobs on Kubernetes, Cloud Run, ECS or Batch. JARs for Spark in Scala or Java. dbt projects as a versioned project bundle or container with dbt and packages. Airflow DAG bundles or images. Databricks bundles. Terraform modules with version tags. Each becomes an immutable artifact in a registry, tagged with version and commit.

**Semantic versioning in practice**

MAJOR when consumers must change (removed function, changed output schema), MINOR for compatible additions, PATCH for fixes. Pre-releases like 2.0.0rc1 sort before 2.0.0. Below 1.0.0 anything may change. For internal pipelines a version is still useful: logs and data lineage can record which version produced each table partition, which is invaluable when investigating.

**Calendar versioning**

Some teams use dates (2026.12.1), which fits continuously released applications where compatibility promises are not the main concern. Libraries consumed by others usually use semantic versioning.

**Automating versions and changelogs**

Conventional Commits (feat:, fix:, feat!: for breaking) allow tools like release-please or semantic-release to calculate the next version and write the changelog. Tags trigger the release pipeline that builds and publishes. Hand-edited versions are often forgotten.

**Dependencies**

Applications and pipelines pin exact versions with lock files for reproducibility. Libraries declare compatible ranges so they do not conflict in consumers' environments. Automated update tools (Dependabot, Renovate) open pull requests for new versions, and CI proves whether they work. Never use unbounded latest in production.

**Container images**

Tag with version and commit, deploy by digest (sha256), which is immutable while tags can move. Use small, maintained base images, pin them by digest, rebuild regularly for security fixes, scan, and sign. Multi-stage builds keep build tools out of runtime images.

**Supply chain security**

SBOM (software bill of materials) lists components in an artifact, helpful when a vulnerability is announced: you can find affected images in minutes. Provenance attestations (SLSA levels) record how and where an artifact was built. Signing with Sigstore cosign lets deployment verify the signature. These are increasingly required by security teams and regulations.

**Retention of artifacts**

Keep released versions long enough to roll back and to reproduce past results, often a year or more for regulated pipelines. Clean up unreleased builds with lifecycle rules.

**Data versions**

Code versions are only half of reproducibility. Table formats give data versions (Delta versions, Iceberg snapshots), and recording the input snapshot IDs used by a run with the code version lets you reproduce an output exactly. Tools like lakeFS add Git-like branches for data.

**Conventional Commits decide the bump**

```python
commits = ["fix: handle empty file", "feat: add store dimension", "docs: readme", "feat!: rename revenue to net_revenue"]
bump = "major" if any("!" in c.split(":")[0] for c in commits) else "minor" if any(c.startswith("feat") for c in commits) else "patch"
print(bump)
```

**Output:** major

**Record code version and data snapshot per output**

```sql
CREATE TABLE run_log AS SELECT * FROM (VALUES ('2026-12-03', '1.4.2', 'orders@v812'), ('2026-12-04', '1.5.0', 'orders@v820')) AS t(partition_day, code_version, input_snapshot);
SELECT code_version, input_snapshot FROM run_log WHERE partition_day = '2026-12-04';
```

**Result:** 1.5.0 and orders@v820. Enough to reproduce or explain that partition exactly.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Package and image registry | CodeArtifact, ECR | Artifact Registry |
| Image scanning | ECR scanning, Inspector | Artifact Analysis |

## Examples

**Python: next semantic version**

```python
def bump(version, change):
    major, minor, patch = map(int, version.split("."))
    return {"breaking": f"{major + 1}.0.0", "feature": f"{major}.{minor + 1}.0", "fix": f"{major}.{minor}.{patch + 1}"}[change]

print(bump("1.4.2", "fix"), bump("1.4.2", "feature"), bump("1.4.2", "breaking"))
```

**Output:** 1.4.3 1.5.0 2.0.0

**Python: compare versions correctly**

```python
from packaging.version import Version

versions = ["1.10.0", "1.9.3", "1.10.0rc1"]
print(sorted(versions), sorted(versions, key=Version))
```

**Output:** text sort gives ['1.10.0', '1.10.0rc1', '1.9.3'], version sort gives ['1.9.3', '1.10.0rc1', '1.10.0']

**Python: content digest identifies an artifact**

```python
import hashlib

build = b"wheel contents v1.4.3"
print("sha256:" + hashlib.sha256(build).hexdigest()[:16])
```

**Output:** a digest that changes if one byte changes. Deploy by digest, not by a moving tag like latest.

## Common Pitfalls

- Deploying "latest" so nobody knows what runs
- Rebuilding the same version with different content
- No link from artifact to commit
- Unpinned dependencies inside images

## Interview Questions

**1. What is semantic versioning?**

MAJOR.MINOR.PATCH, where the part that changes tells consumers if the change is breaking, a feature or a fix.

**2. Why are artifacts immutable?**

So the tested artifact is exactly the deployed one, and rollback can return to a known version.

**3. How do you version a data pipeline?**

Git tags and artifact versions for code, contract versions for data interfaces, and table history for data.

## Interview Answers in Depth

**How do you version and release a data pipeline?**

**Strong answer:** Conventional commits and automated semantic versions, a tag triggers a pipeline that builds the artifact once (wheel or image), scans and signs it, publishes to a registry, and deploys by digest. Each run logs the code version and input snapshots, so outputs are traceable.

**Follow-up: how do you roll back?** Deploy the previous artifact version, then repair data written by the bad one.

**Why not deploy the latest tag?**

**Strong answer:** It can change without notice, so you cannot know or reproduce what ran. Digests and versions are immutable.

**Trap:** rebuilding a released version with new content under the same number.

**What is an SBOM for?**

**Strong answer:** Listing components in an artifact, so you can find what is affected by a new vulnerability and meet supply chain requirements.

## Links

- Project Structure and Packaging
- Registries and Image Security
