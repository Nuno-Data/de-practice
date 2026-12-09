# Pods, Deployments and Services

## Summary

A **pod** is the smallest unit: one or more containers sharing network and storage. A **Deployment** keeps a number of identical pods running and rolls out new versions. A **Service** gives pods a stable name and address and balances traffic between them.

## Key Concepts

| Object | Purpose |
|---|---|
| Pod | Containers scheduled together, shared IP |
| ReplicaSet | Keeps N pods with a template (managed by Deployments) |
| Deployment | Stateless apps with rolling updates and rollback |
| StatefulSet | Stable names and own storage per pod (databases, Kafka) |
| DaemonSet | One pod per node (log and metric agents) |
| Service | Stable virtual IP and DNS name for a set of pods |
| Ingress, Gateway API | HTTP routing from outside the cluster |

**Service types**

| Service type | Reachable from |
|---|---|
| ClusterIP | Inside the cluster (default) |
| NodePort | A port on every node |
| LoadBalancer | A cloud load balancer |
| Headless | DNS returns pod addresses directly (StatefulSets) |

**Probes**

- Readiness: is the pod ready for traffic, if not it is removed from the Service
- Liveness: is it stuck, if so the container restarts
- Startup: gives slow starters time before liveness checks

## Deep Dive

**Pods**

A pod is one or more containers that always run together on one node, share a network namespace (one IP, localhost between them) and can share volumes. Most pods have one main container. Additional patterns: init containers run to completion before the main container (wait for a dependency, download configuration, run migrations), and sidecars run alongside it (log shipping, proxies, secret refreshing). Kubernetes now supports native sidecars as init containers with restartPolicy Always, so they start first and stop last, which fixes the old problem of Jobs that never finished because a sidecar kept running.

**Deployments and rollouts**

A Deployment manages ReplicaSets. Changing the pod template (new image) creates a new ReplicaSet and shifts pods from old to new according to maxSurge and maxUnavailable. Each rollout is recorded, so kubectl rollout undo returns to the previous ReplicaSet. Rollouts pause automatically if new pods never become ready (progressDeadlineSeconds marks failure). The Recreate strategy stops all old pods first, needed when two versions must never run at once.

**StatefulSets**

Pods get stable names (kafka-0, kafka-1), stable DNS through a headless Service, their own PersistentVolumeClaims that follow them, and ordered startup and updates. Used for databases, Kafka, ZooKeeper and similar. Operators often build on StatefulSets and add failover logic. Many teams still prefer managed databases and Kafka, because stateful operations are where Kubernetes is hardest.

**Services in depth**

A Service selects pods by label and gets a stable cluster IP and DNS name (ingest-api.data.svc.cluster.local). EndpointSlices list the ready pod IPs. Traffic to the cluster IP is spread across ready endpoints by kube-proxy rules or eBPF. A headless Service (clusterIP None) returns pod IPs directly, for clients that must address individual pods. LoadBalancer Services ask the cloud for a load balancer. For HTTP routing by host and path, use an Ingress or the newer Gateway API, which separates infrastructure roles and supports traffic splitting.

**Probes done right**

Readiness should reflect whether this pod can serve: started, caches loaded, can reach essential local dependencies. Liveness should detect a stuck process only, and must not depend on external systems; otherwise a database outage restarts every pod at once and makes recovery harder. Startup probes protect slow starters (JVM, large model loading) from liveness kills.

**Graceful termination**

On deletion, the pod is removed from Service endpoints and receives SIGTERM at roughly the same time. A short preStop sleep gives load balancers time to stop sending traffic. Then the app drains in-flight work within terminationGracePeriodSeconds. Consumers of Kafka or queues should commit offsets and leave the group cleanly.

**Disruptions and availability**

PodDisruptionBudgets limit how many pods of an app can be evicted at once during node upgrades or scale-down. Spread replicas across zones with topology spread constraints. Horizontal Pod Autoscaler scales replicas on CPU, memory or custom metrics such as queue length (KEDA scales on Kafka lag, queue depth and more, even to zero).

**Data engineering uses**

Deployments for ingestion APIs, stream consumers, schema registries and internal tools; StatefulSets for self-hosted Kafka or databases; Jobs for batch, covered on the Jobs page.

**Rolling update step by step**

```python
replicas, max_surge, max_unavailable = 4, 1, 0
old, new, steps = replicas, 0, 0
while new < replicas:
    new += 1
    old -= 1
    steps += 1
    assert old + new <= replicas + max_surge and old + new >= replicas - max_unavailable
print(steps, old, new)
```

**Output:** 4 0 4. With surge 1 and unavailable 0, one new pod is added and one old removed per step, so capacity never drops.

**Scale replicas on consumer lag (KEDA idea)**

```python
import math

lag, target_per_replica, max_replicas, partitions = 45_000, 5_000, 20, 12
print(min(math.ceil(lag / target_per_replica), max_replicas, partitions))
```

**Output:** 9. Lag needs 9 consumers; more than the partition count (12) would sit idle.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| LoadBalancer services | Network Load Balancer | Cloud Load Balancing |
| Ingress | AWS Load Balancer Controller (ALB) | GKE Ingress, Gateway |
| Stateful managed alternative | RDS, MSK | Cloud SQL, Managed Kafka |

## Examples

**deployment.yaml (not run here)**

```text
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ingest-api
  labels: {app: ingest-api}
spec:
  replicas: 3
  selector:
    matchLabels: {app: ingest-api}
  strategy:
    rollingUpdate: {maxSurge: 1, maxUnavailable: 0}
  template:
    metadata:
      labels: {app: ingest-api}
    spec:
      containers:
        - name: api
          image: registry.example.com/ingest-api:1.4.2
          ports: [{containerPort: 8080}]
          readinessProbe:
            httpGet: {path: /ready, port: 8080}
          resources:
            requests: {cpu: 250m, memory: 256Mi}
            limits: {memory: 512Mi}
---
apiVersion: v1
kind: Service
metadata:
  name: ingest-api
spec:
  selector: {app: ingest-api}
  ports: [{port: 80, targetPort: 8080}]
```

**Python: rolling update bounds**

```python
import math

replicas, surge, unavailable = 10, "25%", "25%"
max_pods = replicas + math.ceil(replicas * int(surge[:-1]) / 100)
min_ready = replicas - math.floor(replicas * int(unavailable[:-1]) / 100)
print(max_pods, min_ready)
```

**Output:** 13 8. Surge rounds up and unavailable rounds down, so at most 13 pods exist and at least 8 serve traffic.

**Python: round robin across ready pods**

```python
from itertools import cycle

ready = cycle(["pod-a", "pod-c"])
print([next(ready) for _ in range(4)])
```

**Output:** ['pod-a', 'pod-c', 'pod-a', 'pod-c']. pod-b failed its readiness probe and gets no traffic.

## Common Pitfalls

- No readiness probe, so traffic reaches pods that are still starting
- Liveness probes that check dependencies and restart healthy pods during a database outage
- Running databases in a Deployment instead of a StatefulSet or a managed service
- Selectors that accidentally match pods of another app

## Interview Questions

**1. Deployment or StatefulSet?**

Deployment for interchangeable stateless pods. StatefulSet when each pod needs a stable identity and its own storage.

**2. How does a Service find pods?**

By label selector, routing to pods that are ready.

**3. Readiness or liveness probe?**

Readiness controls traffic, liveness restarts stuck containers.

## Interview Answers in Depth

**How would you deploy a Kafka consumer service on Kubernetes?**

**Strong answer:** A Deployment with replicas up to the partition count, resources set, readiness based on the consumer being assigned, graceful shutdown that commits offsets on SIGTERM, a PodDisruptionBudget, zone spreading, and KEDA scaling on consumer lag. Configuration from ConfigMaps, credentials from a secret store with workload identity.

**Follow-up: why not more replicas than partitions?** Extra consumers in a group get no partitions.

**A database outage restarted all my pods. Why?**

**Strong answer:** The liveness probe checked the database. Liveness should check only the process itself, readiness can reflect dependencies.

**Trap:** putting the same deep health check in both probes.

**How does traffic reach a pod from outside?**

**Strong answer:** Through a load balancer created by a LoadBalancer Service or an Ingress or Gateway controller, then to the Service, then to ready pod endpoints.

## Links

- Kubernetes Architecture
- Rollbacks and Deployment Strategies
