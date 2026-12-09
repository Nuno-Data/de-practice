# Docker Images and Layers

## Summary

An image is a **read-only template made of stacked layers**, each created by an instruction in a Dockerfile. A container is a running instance with a writable layer on top. Layers are cached and shared, which makes builds and downloads fast when instructions are ordered well.

## Key Concepts

| Term | Meaning |
|---|---|
| Image | Layers plus metadata (command, environment, user) |
| Layer | File system changes from one instruction, identified by a content hash |
| Tag | Movable name such as python:3.13-slim |
| Digest | Immutable sha256 identifier of an image manifest |
| Registry | Server that stores images (Docker Hub, ECR, Artifact Registry) |
| Multi-platform image | One tag with variants for amd64 and arm64 |

**Build cache**

- Each instruction's layer is reused if the instruction and its inputs did not change
- When one layer changes, every layer after it is rebuilt
- So copy dependency files and install them before copying source code

**Size matters**

- Smaller images download and start faster and have fewer vulnerabilities
- Slim and distroless base images, multi-stage builds, and removing caches reduce size
- Files deleted in a later layer still exist in the earlier layer

## Deep Dive

**How an image is stored**

An image consists of a manifest, a configuration and a list of layers. Each layer is a compressed tar archive of file changes, identified by the sha256 hash of its content. The configuration holds environment variables, the user, the working directory, the entrypoint and the history. The manifest lists the configuration and layers by digest, and its own hash is the image digest. A multi-platform image adds an index that points to one manifest per platform. Because everything is addressed by content, identical layers are stored and downloaded once, even if many images use them.

**The union file system**

At runtime, the layers are stacked read-only with overlayfs, and a thin writable layer is added on top. Reading a file finds the topmost version. Changing a file from a lower layer copies it up into the writable layer first (copy-on-write), which is slow for big files, one reason databases write to volumes. Deleting a file adds a whiteout marker: the bytes remain in the lower layer and in the image size. That is why "RUN rm" in a later instruction does not make an image smaller, and why a secret copied and later deleted is still in the image.

**The build cache in detail**

For each instruction, the builder checks if a layer exists for the same parent and the same instruction. For COPY and ADD, it also compares a checksum of the copied files. A hit reuses the layer; the first miss rebuilds that instruction and everything after it. RUN instructions are cached by their command text only: "RUN apt-get update" will be reused for months unless something before it changes. That is why apt-get update and install go in one RUN, and why CI pipelines rebuild without cache periodically to pick up security fixes.

**BuildKit**

The modern builder (default in current Docker) builds independent stages in parallel, skips unused stages, supports cache mounts (keep pip's cache between builds without putting it in the image), secret mounts, SSH forwarding, and exporting cache to a registry so CI runners share it. docker buildx builds multi-platform images.

**Choosing a base image**

Full images (python:3.13) include compilers and many tools: convenient, large, more vulnerabilities. Slim variants remove most of that. Alpine is tiny but uses musl libc, so many Python wheels must compile from source, making builds slow and sometimes behaving differently: for data work, Debian slim is usually the better default. Distroless images contain only the runtime and no shell, which improves security but makes debugging harder (use ephemeral debug containers). Pin the base by version and digest, and update it with automated pull requests.

**Image size for data images**

Data images get big: pandas, pyarrow, Spark, JDBC drivers. Size affects pull time on every new node, which matters for autoscaling and for Kubernetes tasks that start a fresh pod. Techniques: multi-stage builds, no-cache pip installs, only needed extras, separate images for separate jobs instead of one image with everything, and pre-pulling or image streaming (GKE image streaming, lazy-loading snapshotters) for very large images.

**Tags, digests and immutability**

A tag is a pointer that can move: python:3.13-slim gets new digests every time Debian or Python publishes a fix. Use tags for readability and digests for deployment. Registries can enforce immutable tags so a version tag never changes after a push.

**Ordering instructions for the cache**

```python
def rebuilt(order, changed):
    return order[order.index(changed):]

bad = ["FROM", "COPY . .", "RUN pip install -r requirements.txt", "CMD"]
good = ["FROM", "COPY requirements.txt .", "RUN pip install -r requirements.txt", "COPY . .", "CMD"]
print(len(rebuilt(bad, "COPY . .")), len(rebuilt(good, "COPY . .")))
```

**Output:** 3 2. With the bad order a code change reruns pip install, with the good order only the code layer and CMD are rebuilt.

**Deleted files still count**

```python
layers = [("base", 80), ("download data.zip", 500), ("rm data.zip", 0)]
print(sum(mb for _, mb in layers), "MB image, although data.zip is not visible")
```

**Output:** 580 MB image, although data.zip is not visible. Download, use and delete in the same RUN, or use a multi-stage build.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Image registry | ECR | Artifact Registry |
| Build images | CodeBuild | Cloud Build |
| Base images | Amazon Linux, ECR Public Gallery | Google distroless images |

## Examples

**Python: layer cache invalidation**

```python
layers = ["FROM python:3.13-slim", "COPY requirements.txt", "RUN pip install", "COPY src/", "CMD"]
changed = "COPY src/"
first = layers.index(changed)
print("cached:", layers[:first])
print("rebuilt:", layers[first:])
```

**Output:** cached: the first three layers, rebuilt: COPY src/ and CMD. Changing code does not reinstall dependencies.

**Python: content addressing**

```python
import hashlib

layer = b"pandas==2.3.3\nduckdb==1.4.1\n"
print(hashlib.sha256(layer).hexdigest()[:12], hashlib.sha256(layer).hexdigest() == hashlib.sha256(bytes(layer)).hexdigest())
```

**Output:** a 12-character prefix and True. The same content always gives the same digest, so layers are shared.

**SQL: biggest layers in an image**

```sql
CREATE TABLE layers AS SELECT * FROM (VALUES (1, 'base os', 75), (2, 'apt packages', 210), (3, 'pip install', 380), (4, 'source code', 2)) AS t(pos, step, mb);
SELECT step, mb, round(mb * 100.0 / SUM(mb) OVER (), 1) AS pct FROM layers ORDER BY mb DESC LIMIT 2;
```

**Result:** pip install 380 (57.0 percent) and apt packages 210 (31.5 percent): the places to slim down.

**Shell: inspect an image (not run here)**

```text
docker image history python:3.13-slim
docker buildx imagetools inspect python:3.13-slim
```

## Common Pitfalls

- Copying the whole project before installing dependencies, so every change reinstalls everything
- Deleting files in a separate RUN and expecting a smaller image
- Deploying by tag latest, which changes without notice
- Building on an arm64 laptop and deploying to amd64 servers without a multi-platform build

## Interview Questions

**1. What is an image layer?**

The file system changes from one Dockerfile instruction, stored by content hash and reused by the cache and between images.

**2. How do you speed up Docker builds?**

Order instructions from least to most frequently changing, copy dependency files first, use a .dockerignore and cache mounts.

**3. Tag or digest?**

Tags are convenient but movable. Digests are immutable, so deploy by digest.

## Interview Answers in Depth

**Why is my Docker image 2 GB and how would you reduce it?**

**Strong answer:** Check docker image history to find big layers. Usual causes: a full base image, build tools left in, pip caches, data or .git copied in, and files deleted in later layers. Fix with a slim base, multi-stage builds, --no-cache-dir, a .dockerignore, and doing download-use-delete in one RUN.

**Follow-up: why does size matter?** Pull time on new nodes and autoscaling, storage, and the number of vulnerabilities.

**Why did my build not pick up a new package version?**

**Strong answer:** The RUN layer was cached because its command text did not change. Pin versions in a lock file that is copied before the install, so a change invalidates the cache, and rebuild without cache regularly.

**Alpine for Python data images?**

**Strong answer:** Usually not: musl means many wheels compile from source. Debian slim or distroless are better defaults.

**Trap:** choosing the smallest base image without considering build time and compatibility.

## Links

- Writing Dockerfiles
- Artifacts, Versioning and Releases
