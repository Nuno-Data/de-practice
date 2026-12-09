# Containers vs Virtual Machines

## Summary

A container packages an application with its dependencies and **runs it as an isolated process on the host's kernel**. A virtual machine runs a **whole guest operating system on virtual hardware**. Containers start in seconds and are small. VMs give stronger isolation.

## Key Concepts

| Aspect | Container | Virtual machine |
|---|---|---|
| Isolation | Namespaces and cgroups on a shared kernel | Hypervisor, separate kernel |
| Size | Megabytes | Gigabytes |
| Start time | Milliseconds to seconds | Tens of seconds to minutes |
| Density | Many per host | Fewer per host |
| Security boundary | Weaker, kernel shared | Stronger |
| Typical use | Jobs, services, reproducible environments | Different OS, strong isolation, legacy |

**Linux building blocks**

- Namespaces isolate what a process sees: process IDs, network, mounts, users, host name
- cgroups limit what a process uses: CPU, memory, I/O
- Union file systems stack read-only image layers with a thin writable layer
- OCI standards define image format and runtime, so images run on Docker, containerd, Podman and Kubernetes

**Why data engineers use containers**

- Same Python, Java and library versions on a laptop, in CI and in production
- Package Spark jobs, dbt projects and Airflow tasks with their dependencies
- Run databases and Kafka locally for development and integration tests

## Deep Dive

**The problem containers solve**

"It works on my machine" is a dependency problem: a job needs Python 3.13, a specific pandas, a system library for Postgres, and a Java runtime for a connector. Installing those on shared servers creates conflicts between teams and drift over time. Containers put the application and everything it needs into one artifact that runs the same on a laptop, in CI and in production. For data engineers this is the main value: reproducible jobs and environments, not microservices.

**What a container really is**

A container is not a small VM. It is an ordinary Linux process that the kernel shows a restricted view of the world. Namespaces give it its own process tree (it sees itself as PID 1), its own network stack and IP, its own mount table and file system root, its own host name, and optionally its own user ID mapping. cgroups limit how much CPU, memory and I/O it can use and account for it. The root file system comes from the image layers plus a writable layer. Nothing else is special. You can see container processes with ps on the host.

**What a VM really is**

A hypervisor (KVM, Hyper-V, Xen, Nitro) presents virtual hardware, and a full guest operating system with its own kernel boots on it. The boundary is the hardware virtualization interface, which is small and well tested. That is why clouds isolate customers with VMs, and why containers of different customers usually run in separate VMs.

**Security implications**

All containers on a host share one kernel. A kernel vulnerability or a misconfiguration (privileged mode, mounting the Docker socket, host paths) can let a process escape to the host. Mitigations: run as non-root, drop capabilities, use seccomp and AppArmor or SELinux profiles, read-only root file systems, and user namespaces. For untrusted code, use sandboxed runtimes such as gVisor (GKE Sandbox) or microVMs such as Firecracker (used by Lambda and Fargate), which give VM-like isolation with container-like speed.

**Containers on macOS and Windows**

Linux containers need a Linux kernel, so Docker Desktop on macOS and Windows runs a small Linux VM and the containers inside it. That is why file sharing with the host can be slow and why the VM's memory limit caps containers. Apple Silicon machines are arm64: images built there will not run on amd64 servers unless you build multi-platform images.

**The standards**

The Open Container Initiative defines the image format, the runtime specification and the distribution protocol. Docker builds OCI images, and Kubernetes runs them through containerd or CRI-O. Kubernetes removed its built-in Docker integration (dockershim) in version 1.24, but images built with Docker still run, because they are OCI images. Podman is a daemonless alternative with a compatible command line.

**Trade-offs in practice**

Containers start in under a second, so you can run one per task and throw it away. Density is high because there is no guest OS per workload. VMs still win for strong isolation, different kernels, Windows workloads, and long-lived servers with special kernel tuning. In the cloud you usually combine both: containers on VMs (EKS, GKE nodes) or containers on microVMs (Fargate, Cloud Run).

**Seeing namespaces from a process**

```python
namespaces = ["pid", "net", "mnt", "uts", "ipc", "user", "cgroup"]
host = {ns: f"{ns}:[4026531{i:03d}]" for i, ns in enumerate(namespaces)}
container = {**host, "pid": "pid:[4026532201]", "net": "net:[4026532204]", "mnt": "mnt:[4026532199]", "uts": "uts:[4026532200]"}
print(sorted(ns for ns in namespaces if host[ns] != container[ns]))
```

**Output:** ['mnt', 'net', 'pid', 'uts']. A simulation of /proc/self/ns: the container differs in some namespaces and shares the rest with the host, depending on configuration.

**CPU quota as cgroups apply it**

```python
period_us, quota_us = 100_000, 150_000
print(quota_us / period_us, "CPUs")
demand_ms = 400
per_period = quota_us / 1000
print(round(demand_ms / per_period * period_us / 1000), "ms wall time for 400 ms of CPU work")
```

**Output:** 1.5 CPUs, then 267 ms wall time. That is the best case for parallel work: 400 ms of CPU spread over 1.5 CPUs. A single thread can never use more than one CPU, so it needs 400 ms either way.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Run a container without servers | ECS on Fargate, Lambda container images | Cloud Run services and jobs |
| Managed Kubernetes | EKS | GKE (Standard, Autopilot) |
| Batch containers | AWS Batch | Cloud Run jobs, Batch |
| Virtual machines | EC2 | Compute Engine |

## Examples

**Python: why containers start faster**

```python
vm = {"boot_os": 30.0, "start_app": 2.0}
container = {"create_namespaces": 0.05, "start_app": 2.0}
print(sum(vm.values()), sum(container.values()), round(sum(vm.values()) / sum(container.values()), 1))
```

**Output:** 32.0 2.05 15.6. Illustrative seconds: the container skips booting an operating system.

**Python: cgroup-style memory limit**

```python
limit_mb = 512
allocations = [100, 150, 200, 120]
used = 0
for i, a in enumerate(allocations, 1):
    used += a
    if used > limit_mb:
        print(f"allocation {i} -> OOMKilled at {used} MB")
        break
else:
    print("within limit", used)
```

**Output:** allocation 4 -> OOMKilled at 570 MB. The kernel kills the process when it passes its memory limit.

**Shell: inspect isolation (not run here)**

```text
docker run --rm --memory 512m --cpus 1 python:3.13-slim python -c "import os; print(os.getpid())"
docker stats --no-stream
```

## Common Pitfalls

- Treating containers as a strong security boundary for untrusted code
- Running everything as root inside the container
- Storing data in the container's writable layer, which disappears with it
- Assuming a container built for one CPU architecture runs on another (amd64 and arm64)

## Interview Questions

**1. What is the difference between a container and a VM?**

A container is an isolated process sharing the host kernel. A VM runs its own kernel on virtual hardware. Containers are lighter, VMs isolate more strongly.

**2. Which Linux features make containers possible?**

Namespaces for isolation, cgroups for resource limits, and layered file systems for images.

**3. Why would you still use a VM?**

Different operating system kernels, strong isolation for untrusted workloads, or software that needs a full machine.

## Interview Answers in Depth

**Explain the difference between containers and VMs to a non-technical manager.**

**Strong answer:** A VM is a whole separate computer simulated in software, with its own operating system. A container is a sealed box for one application that shares the operating system of the machine. Containers are lighter and start instantly, so we can package each job with exactly what it needs. VMs separate more strongly, so we use them where isolation matters most.

**Follow-up: and technically?** Containers are processes isolated by namespaces and limited by cgroups on a shared kernel, VMs have their own kernel on a hypervisor.

**Is it safe to run untrusted code in a container?**

**Strong answer:** Not by default, because the kernel is shared. I would use a sandboxed runtime like gVisor or microVMs, plus non-root users, dropped capabilities and seccomp.

**Trap:** saying containers are as isolated as VMs.

**Why does an image built on a Mac fail on a Linux server?**

**Strong answer:** The Mac is arm64 and the server amd64. Build a multi-platform image with buildx or build in CI on the target architecture.

## Links

- Docker Images and Layers
- Distributed Systems Basics
