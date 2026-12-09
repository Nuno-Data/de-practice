# ConfigMaps, Secrets and Storage

## Summary

Kubernetes separates **configuration (ConfigMaps)** and **sensitive values (Secrets)** from images, and provides **persistent storage through volumes, PersistentVolumeClaims and StorageClasses**. Secrets are only base64 encoded by default, so protect them with encryption, RBAC or an external secret store.

## Key Concepts

| Object | Purpose |
|---|---|
| ConfigMap | Non-sensitive settings as environment variables or files |
| Secret | Sensitive values, base64 encoded, can be encrypted at rest |
| PersistentVolume (PV) | A piece of storage in the cluster |
| PersistentVolumeClaim (PVC) | A pod's request for storage |
| StorageClass | How to create volumes dynamically (disk type, reclaim policy) |
| emptyDir | Scratch space that lives as long as the pod |

**Access modes**

| Access mode | Meaning |
|---|---|
| ReadWriteOnce | One node reads and writes (cloud disks) |
| ReadOnlyMany | Many nodes read |
| ReadWriteMany | Many nodes read and write (file storage) |

**Better secrets**

- Encrypt Secrets at rest with a cloud KMS key
- External Secrets Operator or the Secrets Store CSI driver to read from a cloud secret manager
- Workload identity so pods access cloud services without keys

## Deep Dive

**Configuration outside the image**

Build one image and run it in every environment with different configuration. ConfigMaps hold settings as key-value pairs or whole files, consumed as environment variables (envFrom, valueFrom) or as mounted files. Mounted files update in the pod when the ConfigMap changes (after a delay), environment variables do not, so apps must restart to see changes. A common pattern is to put a hash of the configuration in a pod annotation, so a change triggers a rollout. Helm and Kustomize do this with checksum annotations and generated names.

**What Secrets really protect**

A Secret is like a ConfigMap with some extra care: it is kept out of logs by kubectl describe, can be mounted on tmpfs, and access can be restricted by RBAC. But values are only base64 encoded in the API and, unless configured, stored unencrypted in etcd. Anyone who can create pods in a namespace can mount any Secret in that namespace. So: enable encryption at rest with a KMS key (managed clusters offer this), grant get and list on Secrets narrowly, and keep secret YAML out of Git.

**External secret stores**

Better: keep secrets in AWS Secrets Manager, Google Secret Manager or Vault, and sync them. External Secrets Operator creates Kubernetes Secrets from the external store and refreshes them. The Secrets Store CSI driver mounts them as files directly. Sealed Secrets encrypts secrets so the encrypted form can live in Git. Rotation then happens in one place.

**Workload identity instead of keys**

The best secret is no secret. A pod runs as a Kubernetes service account; the cloud maps it to an IAM role (EKS Pod Identity or IRSA) or a Google service account (Workload Identity Federation for GKE). The pod gets short-lived cloud credentials automatically. No access keys to store, rotate or leak. Data jobs reading S3 or BigQuery should always use this.

**Storage model**

Pods request storage with a PersistentVolumeClaim specifying size, access mode and StorageClass. The StorageClass's provisioner (a CSI driver) creates a cloud disk and a PersistentVolume, which is then bound to the claim. volumeBindingMode WaitForFirstConsumer delays creation until the pod is scheduled, so the disk is created in the right zone. Block disks are zonal and ReadWriteOnce: a pod moved to another zone cannot attach its disk, a common surprise with StatefulSets. Reclaim policy Retain keeps the disk after the claim is deleted; Delete removes it.

**Scratch storage for data jobs**

emptyDir volumes provide per-pod scratch space on the node's disk or memory (medium Memory), deleted with the pod. Spark on Kubernetes uses them for shuffle and spill, and local NVMe SSD node pools speed this up a lot. Set ephemeral-storage requests and limits, or a job writing large temporary files can fill the node disk and get evicted.

**Object storage as the main data layer**

For data platforms, durable data belongs in object storage and table formats, not in volumes. Volumes are for databases, caches and scratch. Cloud Storage FUSE and Mountpoint for S3 mount buckets as file systems for tools that need file paths, with limits on semantics and performance.

**Rollout on config change**

```python
import hashlib, json

def checksum(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:8]

old = {"BATCH_SIZE": "5000"}
new = {"BATCH_SIZE": "8000"}
print(checksum(old) != checksum(new), checksum(old) == checksum(dict(old)))
```

**Output:** True True. A changed config changes the annotation, which changes the pod template and triggers a rolling restart.

**Who can read the secret**

```sql
CREATE TABLE grants AS SELECT * FROM (VALUES ('team-a', 'data', 'create', 'pods'), ('ci', 'data', 'get', 'secrets'), ('analyst', 'data', 'get', 'configmaps')) AS t(subject, namespace, verb, resource);
SELECT subject, 'can read secrets' AS risk FROM grants WHERE namespace = 'data' AND ((verb IN ('get', 'list') AND resource = 'secrets') OR (verb = 'create' AND resource = 'pods')) ORDER BY subject;
```

**Result:** ci and team-a. Creating pods in a namespace is enough to mount and read its Secrets, so audit both permissions.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Secret store | Secrets Manager, Parameter Store | Secret Manager |
| Pod identity for cloud APIs | EKS Pod Identity, IRSA | Workload Identity Federation for GKE |
| Block volumes | EBS CSI driver | Persistent Disk CSI driver |
| Shared volumes | EFS CSI driver | Filestore CSI driver, Cloud Storage FUSE |

## Examples

**Python: base64 is not encryption**

```python
import base64

stored = base64.b64encode(b"s3cr3t-demo").decode()
print(stored, base64.b64decode(stored).decode())
```

**Output:** czNjcjN0LWRlbW8= s3cr3t-demo. Anyone who can read the Secret object can decode it.

**Python: configuration precedence**

```python
image_default = {"LOG_LEVEL": "INFO", "BATCH": "1000"}
configmap = {"BATCH": "5000"}
pod_env = {"LOG_LEVEL": "DEBUG"}
print({**image_default, **configmap, **pod_env})
```

**Output:** {'LOG_LEVEL': 'DEBUG', 'BATCH': '5000'}. Later sources override earlier ones, like explicit env over envFrom in a pod.

**configmap and pvc (not run here)**

```text
apiVersion: v1
kind: ConfigMap
metadata: {name: etl-config}
data:
  BATCH_SIZE: "5000"
  TARGET_BUCKET: lake-prod
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata: {name: spark-scratch}
spec:
  accessModes: [ReadWriteOnce]
  storageClassName: fast-ssd
  resources:
    requests: {storage: 100Gi}
```

## Common Pitfalls

- Committing Secret YAML with real values to Git
- Thinking base64 protects secrets
- Expecting ReadWriteOnce disks to be shared by pods on different nodes
- Reclaim policy Delete removing data when a claim is deleted

## Interview Questions

**1. Are Kubernetes Secrets secure?**

Only base64 by default. Enable encryption at rest, restrict RBAC, and preferably sync from a cloud secret manager.

**2. How does a pod get cloud permissions without keys?**

Workload identity: the pod's service account is mapped to a cloud role.

**3. PV or PVC?**

A PV is the storage, a PVC is the request a pod uses. StorageClasses create PVs on demand.

## Interview Answers in Depth

**How do your Kubernetes jobs get database passwords and cloud access?**

**Strong answer:** Cloud access through workload identity, so no keys. Database passwords live in the cloud secret manager and are synced by External Secrets Operator or mounted by the CSI driver, with RBAC limiting who can read them, etcd encryption with KMS, and rotation in the secret manager.

**Follow-up: what about local development?** Fake values from a local file that is not committed, or developer credentials with limited rights.

**I changed a ConfigMap but the app still uses old values. Why?**

**Strong answer:** Environment variables are read at start. Restart via a rollout, ideally automatic with a checksum annotation.

**My StatefulSet pod is stuck Pending after a node failure. Why?**

**Strong answer:** Its disk is zonal and ReadWriteOnce, and no node with capacity exists in that zone. Add capacity in that zone or use regional disks.

**Trap:** believing base64 Secrets are encrypted.

## Links

- Secrets Management
- Volumes and Networking
