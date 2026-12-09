# Helm

## Summary

Helm is the **package manager for Kubernetes**. A chart is a set of templated manifests with default values. You install a release with your own values, upgrade it, and roll it back. Most data tools (Airflow, Spark operator, Kafka operators) are installed with Helm charts.

## Key Concepts

| Term | Meaning |
|---|---|
| Chart | Templates, default values.yaml and Chart.yaml |
| Values | Settings that fill the templates |
| Release | An installed instance of a chart in a namespace |
| Revision | Each install, upgrade or rollback |
| Repository | Where charts are published (HTTP or OCI registry) |
| Dependency | A chart included by another chart |

- helm install, upgrade --install, rollback, uninstall, template, lint
- Values merge: chart defaults, then -f files in order, then --set
- helm template renders YAML without installing, useful in CI and reviews
- Charts can be stored in OCI registries next to images
- Alternatives and companions: Kustomize overlays, GitOps tools (Argo CD, Flux)

## Deep Dive

**Why Helm**

A real application in Kubernetes is many objects: Deployments, Services, ConfigMaps, ServiceAccounts, RBAC, Ingress, PodDisruptionBudgets. Each environment needs slightly different values. Copying YAML per environment drifts. Helm packages the objects as templates with a values file, installs them as a named release, tracks revisions, and supports upgrade and rollback. Most open-source data tools publish charts: the official Apache Airflow chart, Spark Operator, Strimzi, Trino, Superset, MinIO.

**Chart structure**

Chart.yaml holds name, version (of the chart) and appVersion (of the software). values.yaml holds defaults, ideally documented and with a values.schema.json to validate input. templates/ contains manifests with Go template syntax and helper functions (_helpers.tpl). charts/ holds dependencies. Tests in templates/tests run after install with helm test.

**How a release works**

helm upgrade --install renders templates with merged values, compares with the previous revision, and applies changes. Helm 3 uses a three-way merge between the previous release, the new render and the live state. Each revision is stored as a Secret in the release namespace. helm rollback renders an older revision and applies it, which reverts manifests but not data changes made by the application. Use --atomic (or the newer rollback-on-failure option) and --wait so a failed upgrade rolls back automatically.

**Values precedence**

Chart defaults, then parent chart values for subcharts, then -f files in the order given, then --set flags. Maps merge deeply, lists are replaced entirely, a frequent surprise: overriding one item of a list of tolerations replaces all of them.

**Reviewing what will change**

helm template renders locally for linting and policy checks (kubeconform, Kyverno CLI). The helm-diff plugin shows the difference against the live release in a pull request. This brings Helm into the same review process as other code.

**Helm versions**

Helm 3 removed the server-side Tiller component of Helm 2, which had broad cluster permissions; Helm now uses your own credentials. Helm 4 was announced in late 2025 with changes such as server-side apply and a new plugin system; check the release notes and chart compatibility before upgrading tooling.

**Helm, Kustomize and GitOps**

Kustomize patches plain YAML with overlays per environment, built into kubectl; no templating language. Helm is better for distributing configurable packages. GitOps controllers (Argo CD, Flux) watch a Git repository and keep the cluster in sync with it, rendering Helm charts or Kustomize overlays. The cluster then matches Git, drift is detected, and every change goes through a pull request. A common setup: third-party charts with Helm values per environment, managed by Argo CD.

**Helm and Terraform**

Terraform can install Helm releases with the Helm provider, convenient to bootstrap cluster add-ons together with the cluster. For application releases that change often, GitOps or CI pipelines are usually better, because Terraform state and long plans slow frequent changes.

**Lists are replaced, maps merged**

```python
def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

defaults = {"tolerations": [{"key": "spot"}, {"key": "batch"}], "labels": {"team": "data", "tier": "batch"}}
override = {"tolerations": [{"key": "gpu"}], "labels": {"tier": "critical"}}
print(merge(defaults, override))
```

**Output:** {'tolerations': [{'key': 'gpu'}], 'labels': {'team': 'data', 'tier': 'critical'}}. The label map merged, but the list of tolerations was replaced entirely.

**Release history and rollback**

```python
history = [(1, "1.4.0", "superseded"), (2, "1.5.0", "superseded"), (3, "1.6.0", "failed")]
target = max(r for r, _, status in history if status == "superseded")
history.append((4, dict((r, v) for r, v, _ in history)[target], "deployed"))
print(history[-1])
```

**Output:** (4, '1.5.0', 'deployed'). A rollback is a new revision with the old manifests, so history is never rewritten.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Store charts | ECR (OCI) | Artifact Registry (OCI) |
| Managed add-ons | EKS add-ons | GKE add-ons |
| GitOps | Argo CD or Flux on EKS, EKS Capabilities | Config Sync |

## Examples

**Python: values precedence (deep merge)**

```python
def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

defaults = {"replicas": 1, "resources": {"cpu": "500m", "memory": "1Gi"}}
prod = {"replicas": 3, "resources": {"memory": "4Gi"}}
cli = {"replicas": 4}
print(merge(merge(defaults, prod), cli))
```

**Output:** {'replicas': 4, 'resources': {'cpu': '500m', 'memory': '4Gi'}}

**Python: templating idea**

```python
from string import Template

tpl = Template("replicas: $replicas\nimage: $repo:$tag")
print(tpl.substitute(replicas=3, repo="registry.example.com/etl", tag="1.4.2"))
```

**Output:** replicas: 3, then image: registry.example.com/etl:1.4.2. Helm uses Go templates, the idea is the same.

**Shell: install Airflow with values (not run here)**

```text
helm repo add apache-airflow https://airflow.apache.org
helm upgrade --install airflow apache-airflow/airflow -n airflow --create-namespace -f values-prod.yaml --version <pinned>
helm history airflow -n airflow
helm rollback airflow 3 -n airflow
```

## Common Pitfalls

- Not pinning chart versions, so an upgrade brings unexpected changes
- Secrets in values files committed to Git
- Changes made with kubectl that the next helm upgrade overwrites
- Huge templates with logic nobody can review

## Interview Questions

**1. What problem does Helm solve?**

Packaging, parameterizing, versioning and upgrading sets of Kubernetes manifests.

**2. How do you see what a chart will deploy?**

helm template or helm diff in CI, reviewed before applying.

**3. Helm or Kustomize?**

Helm for packaged, parameterized apps, Kustomize for patching plain YAML per environment. They are often combined.

## Interview Answers in Depth

**How do you deploy Airflow on Kubernetes for dev and prod?**

**Strong answer:** The official Apache Airflow chart with a pinned chart version, a base values file plus values per environment, secrets from an external secret store, DAGs baked into a versioned image or synced with git-sync, logs to object storage, and Argo CD or a CI pipeline applying changes after helm diff is reviewed.

**Follow-up: how do you upgrade Airflow itself?** Test the new chart and image in dev, run database migrations, roll out with --wait and atomic rollback, watch the scheduler and tasks.

**My override removed all tolerations. Why?**

**Strong answer:** Helm replaces lists entirely; repeat the full list in the override.

**Helm or Kustomize?**

**Strong answer:** Helm for packaged third-party apps and distributing configurable charts, Kustomize for simple overlays of our own YAML; GitOps tools handle both.

**Trap:** running kubectl edit on Helm-managed objects.

## Links

- Running Airflow and Spark on Kubernetes
- Modules
