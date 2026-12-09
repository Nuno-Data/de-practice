# Kubernetes Architecture

## Summary

Kubernetes is a **container orchestrator**: you declare the desired state (which containers, how many, with what resources), and **controllers continuously make the actual state match it**. A control plane decides, worker nodes run the containers.

## Key Concepts

| Component | Role |
|---|---|
| API server | Front door, validates and stores objects |
| etcd | Consistent key-value store of cluster state |
| Scheduler | Chooses a node for each new pod |
| Controller manager | Runs control loops (Deployments, Jobs, nodes) |
| kubelet | Agent on each node that runs pods |
| Container runtime | containerd or CRI-O, runs containers |
| kube-proxy or CNI data plane | Implements Service networking |

**Declarative model**

- You apply YAML objects, Kubernetes reconciles towards them
- Objects have spec (desired) and status (observed)
- Labels and selectors connect objects, for example Services to pods
- Namespaces divide a cluster for teams and environments

**Managed services**

- The cloud runs the control plane, you manage or rent nodes
- Autopilot or Fargate modes also manage nodes and bill per pod

## Deep Dive

**Why Kubernetes exists**

Running containers on one machine is easy. Running hundreds across many machines raises questions: where to place each one, what to do when a node dies, how to roll out a new version, how containers find each other, how to share capacity among teams. Kubernetes answers these with one consistent API and a set of controllers, based on Google's experience with Borg.

**The control plane**

The API server is the only component that talks to etcd. Everything else, including kubectl, controllers and kubelets, reads and writes through the API server, which authenticates, authorizes (RBAC), runs admission controllers (validation and mutation, for example injecting defaults or enforcing policies), and persists objects. etcd is a consistent key-value store using the Raft consensus algorithm; it needs an odd number of members and is the cluster's source of truth. The scheduler watches for pods without a node, filters nodes that cannot run them (insufficient requested resources, taints, node selectors, affinity), scores the rest, and binds the pod. The controller manager runs loops for Deployments, ReplicaSets, Jobs, nodes, service accounts and more.

**The nodes**

The kubelet watches the API server for pods assigned to its node, asks the container runtime (containerd) to pull images and start containers through the Container Runtime Interface, runs probes, mounts volumes through CSI drivers, and reports status. The CNI plugin gives pods network addresses. kube-proxy or an eBPF data plane (Cilium, GKE Dataplane V2) implements Services.

**Watch and reconcile**

Controllers do not receive commands. They watch objects and compare desired spec with observed status, then act. This level-triggered design is robust: if a controller crashes and restarts, it simply looks at the current state and continues. It also explains common behavior: deleting a pod owned by a Deployment creates a new one, because the ReplicaSet still wants N pods.

**Extending Kubernetes**

Custom Resource Definitions add new object types, and operators are controllers for them. The Spark Operator adds SparkApplication, Strimzi adds Kafka clusters, CloudNativePG adds Postgres clusters, and Airflow can be installed with a chart. Operators encode operational knowledge (upgrades, failover) in code.

**Multi-tenancy**

Namespaces separate teams and environments. RBAC Roles grant verbs on resources per namespace. ResourceQuotas cap total requests per namespace, LimitRanges set defaults per container. Network policies isolate traffic. For hard isolation between untrusted tenants, use separate clusters.

**Managed Kubernetes in practice**

EKS, GKE and AKS run the control plane with high availability and upgrades. You still own node pools (or use Autopilot or Fargate modes), add-ons, upgrades of your workloads to new API versions, security configuration and cost. Kubernetes releases a minor version about three times a year and each is supported for a limited period, so upgrades are a recurring task.

**When it is worth it**

Kubernetes fits organizations with many services and jobs, platform teams, and needs for portability or fine-grained control. For a small data team, managed services (Cloud Run jobs, Batch, serverless Spark, managed Airflow) often deliver the same with far less operational work. Say this in interviews: it shows judgment.

**Scheduling: filter then score**

```python
nodes = {"n1": {"cpu": 2000, "mem": 4096, "taint": None}, "n2": {"cpu": 6000, "mem": 16384, "taint": None}, "n3": {"cpu": 8000, "mem": 32768, "taint": "gpu"}}
pod = {"cpu": 1500, "mem": 6144, "tolerates": None}
fits = {n: v for n, v in nodes.items() if v["cpu"] >= pod["cpu"] and v["mem"] >= pod["mem"] and v["taint"] in (None, pod["tolerates"])}
best = max(fits, key=lambda n: (fits[n]["cpu"] - pod["cpu"]) + (fits[n]["mem"] - pod["mem"]) / 4)
print(sorted(fits), best)
```

**Output:** ['n2'] n2. n1 lacks memory, n3 has a taint the pod does not tolerate.

**Self-healing after deleting a pod**

```python
desired = 3
pods = {"etl-a", "etl-b", "etl-c"}
pods.discard("etl-b")
created = []
while len(pods) < desired:
    name = f"etl-{len(created) + 4}"
    pods.add(name)
    created.append(name)
print(len(pods), created)
```

**Output:** 3 ['etl-4']. Deleting a pod does not reduce replicas: the controller replaces it.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Kubernetes | EKS | GKE |
| Serverless nodes | EKS with Fargate, EKS Auto Mode | GKE Autopilot |
| Node autoscaling | Karpenter, Cluster Autoscaler | Cluster autoscaler, node auto-provisioning |
| Simpler alternative | ECS | Cloud Run |

## Examples

**Python: a reconciliation loop**

```python
desired = 3
actual = ["pod-a", "pod-b"]
for step in range(3):
    if len(actual) < desired:
        actual.append(f"pod-new{step}")
    elif len(actual) > desired:
        actual.pop()
print(len(actual), actual[-1])
```

**Output:** 3 pod-new0. The controller compares desired and actual state and acts until they match.

**Python: label selector**

```python
pods = [{"name": "etl-1", "labels": {"app": "etl", "env": "prod"}}, {"name": "etl-2", "labels": {"app": "etl", "env": "dev"}}, {"name": "api-1", "labels": {"app": "api", "env": "prod"}}]
selector = {"app": "etl", "env": "prod"}
print([p["name"] for p in pods if selector.items() <= p["labels"].items()])
```

**Output:** ['etl-1']

**Shell: explore a cluster (not run here)**

```text
kubectl get nodes -o wide
kubectl get pods -A
kubectl describe pod etl-1 -n data
kubectl api-resources
```

## Common Pitfalls

- Using Kubernetes for a few simple jobs that Cloud Run or ECS would handle
- Changing objects by hand with kubectl edit instead of version-controlled manifests
- One namespace for everything
- Ignoring the cost of idle nodes

## Interview Questions

**1. What does the scheduler do?**

Picks a node for each pending pod based on resource requests, constraints and affinity.

**2. What is reconciliation?**

Controllers repeatedly compare desired state with actual state and act to remove the difference.

**3. When would you not use Kubernetes?**

For a small number of services or jobs where a serverless container platform is cheaper and simpler.

## Interview Answers in Depth

**What happens when you run kubectl apply -f deployment.yaml?**

**Strong answer:** kubectl sends the object to the API server, which authenticates, authorizes, runs admission and stores it in etcd. The Deployment controller creates a ReplicaSet, which creates pods. The scheduler assigns each pod to a node. The kubelet there pulls the image and starts containers through containerd, the CNI gives an IP, probes run, and status flows back to the API server.

**Follow-up: what if a node dies?** The node controller marks it unready, pods are evicted after a timeout, and the ReplicaSet creates replacements on other nodes.

**Why can I not delete a pod permanently?**

**Strong answer:** A controller owns it and recreates it. Scale or delete the Deployment.

**Trap:** deleting pods repeatedly instead of fixing the owner.

**Should a small data team run its own Kubernetes?**

**Strong answer:** Usually not at first. Managed serverless options are cheaper to operate. Kubernetes pays off with many workloads and a platform team.

## Links

- Pods, Deployments and Services
- Architecture: Driver, Executors, Cluster Manager
