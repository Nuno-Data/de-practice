# Volumes and Networking

## Summary

Containers are temporary, so **data that must survive goes into volumes or external storage**. Containers talk to each other through networks, where user-defined networks give **DNS by container name**.

## Key Concepts

| Storage type | Managed by | Use |
|---|---|---|
| Named volume | Docker | Database data, persistent state |
| Bind mount | Host path | Source code in development, config files |
| tmpfs | Memory | Temporary sensitive or fast data |

**Network drivers**

| Network driver | Behavior |
|---|---|
| bridge (default) | Private network on the host, ports published with -p |
| user-defined bridge | Same, plus name resolution between containers |
| host | Shares the host's network, no isolation (Linux) |
| none | No network |

- Publishing -p 5433:5432 maps host port 5433 to container port 5432
- Inside a container, localhost is the container itself, not the host
- Containers on the same user-defined network reach each other by name, for example postgres:5432

## Deep Dive

**Why storage needs thought**

A container's writable layer lives and dies with the container and is slow for heavy writes because of copy-on-write. Anything that must outlive the container goes elsewhere: a named volume, a bind mount, or, for most data engineering, object storage. Production data jobs should be stateless: read inputs from S3 or GCS, write outputs there, keep only scratch data locally. Then containers can be replaced, retried and scaled freely.

**Named volumes, bind mounts and tmpfs**

Named volumes are created and managed by Docker under its data directory, survive container removal, and are the right place for a local Postgres or Kafka data directory. Bind mounts map a host path into the container; ideal in development to edit code on the host and run it in the container, and for mounting config files read-only. On Docker Desktop, bind mounts go through the VM boundary and can be slow for many small files. tmpfs mounts live in memory, useful for temporary secrets or fast scratch space.

**Networking model**

By default each container gets its own network namespace with a virtual ethernet pair connected to a bridge on the host, and outbound traffic goes through NAT. Published ports (-p host:container) add forwarding rules from the host. On a user-defined bridge network, Docker's embedded DNS resolves container names and Compose service names. The default bridge does not provide name resolution, one reason Compose creates its own network.

**Common confusion: localhost**

Inside a container, localhost is the container. To reach Postgres in another container, use its name on the shared network: postgres:5432, using the container port, not the published host port. To reach a service on the host from a container, Docker Desktop provides host.docker.internal. From the host, use localhost and the published port: localhost:5433.

**Binding inside the container**

A server listening on 127.0.0.1 inside a container cannot be reached through a published port, because traffic arrives on the container's network interface. Listen on 0.0.0.0. Conversely, on the host, publishing -p 5432:5432 binds all interfaces, which exposes the database to the network; use -p 127.0.0.1:5432:5432 on shared machines.

**Networking in Kubernetes is different**

Every pod gets its own routable IP in a flat cluster network provided by a CNI plugin (on EKS the VPC CNI gives pods VPC addresses, on GKE pods get alias IPs). Containers in the same pod share one network namespace and talk over localhost, which is how sidecars work. Services give stable names. Network policies restrict which pods may talk to which.

**Storage in the cloud**

For containers on managed platforms, block storage attaches to one node at a time (EBS, Persistent Disk), file storage can be shared (EFS, Filestore), and object storage is accessed over the network. Spark shuffle and temporary files need fast local disk; local NVMe SSDs on nodes are often the cheapest and fastest option for scratch.

**Resolving a service name on a network**

```python
networks = {"etl": {"postgres": "172.20.0.2", "kafka": "172.20.0.3", "job": "172.20.0.4"}, "bridge": {"legacy": "172.17.0.2"}}

def resolve(from_net, name):
    return networks[from_net].get(name, "NXDOMAIN")

print(resolve("etl", "postgres"), resolve("etl", "legacy"))
```

**Output:** 172.20.0.2 NXDOMAIN. Names resolve only for containers on the same user-defined network.

**Which address to use**

```python
def address(caller, target_container_port=5432, published=5433):
    return f"localhost:{published}" if caller == "host" else f"postgres:{target_container_port}"

print(address("host"), address("container"))
```

**Output:** localhost:5433 postgres:5432. The host uses the published port, other containers use the service name and container port.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Persistent block storage | EBS | Persistent Disk, Hyperdisk |
| Shared file storage | EFS | Filestore |
| Object storage instead of volumes | S3 | Cloud Storage |
| Container networking | VPC, awsvpc mode in ECS | VPC, Cloud Run VPC egress |

## Examples

**Python: port mapping**

```python
mappings = {"5433": "postgres:5432", "8080": "airflow:8080"}
host_port = "5433"
print(f"localhost:{host_port} -> {mappings[host_port]}")
```

**Output:** localhost:5433 -> postgres:5432

**Python: data in the writable layer is lost**

```python
container = {"writable_layer": ["/tmp/out.csv"], "volume": ["/data/out.parquet"]}
after_removal = {"volume": container["volume"]}
print(after_removal)
```

**Output:** {'volume': ['/data/out.parquet']}. Only volume data survives removing the container.

**Shell: volumes and a network (not run here)**

```text
docker network create etl
docker volume create pgdata
docker run -d --name postgres --network etl -v pgdata:/var/lib/postgresql/data -e POSTGRES_PASSWORD_FILE=/run/secrets/pg -p 5433:5432 postgres:17
docker run --rm --network etl -v "$PWD/src:/app/src:ro" etl-job --db-host postgres
```

## Common Pitfalls

- Connecting to localhost from one container to reach another
- Bind-mounting over a directory that the image needs
- File permission errors because the container user differs from the host user
- Publishing database ports on all interfaces on a shared machine

## Interview Questions

**1. Volume or bind mount?**

Volumes are managed by Docker and portable, good for data. Bind mounts map host paths, good for development code and config.

**2. How do two containers communicate?**

On a user-defined network by container or service name and the container port.

**3. Why does localhost not work between containers?**

Each container has its own network namespace, so localhost is itself.

## Interview Answers in Depth

**My ETL container cannot connect to Postgres running in another container. How do you debug?**

**Strong answer:** Check both are on the same user-defined network, that the job uses the service name and container port rather than localhost, that Postgres listens on 0.0.0.0 and is ready, and test with a shell in the job container (nslookup, nc). Then credentials and firewall rules.

**Follow-up: and from my laptop?** localhost with the published port.

**Where should a containerized batch job write its output?**

**Strong answer:** To object storage or a database, never only to the container file system. Local disk is for scratch. Then the job is stateless and safe to retry.

**Trap:** writing results to a bind mount on one server and depending on that server.

**How do containers in one Kubernetes pod communicate?**

**Strong answer:** Over localhost, because they share a network namespace, and through shared volumes.

## Links

- Docker Compose
- ConfigMaps, Secrets and Storage
