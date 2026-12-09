# Writing Dockerfiles

## Summary

A Dockerfile is the **recipe for an image**. Good Dockerfiles are reproducible, small, cache-friendly and secure: pinned base images, dependencies before code, multi-stage builds, a non-root user and an exec-form entrypoint.

## Key Concepts

| Instruction | Purpose |
|---|---|
| FROM | Base image, optionally a named stage |
| WORKDIR | Working directory for later instructions |
| COPY | Copy files from the build context (prefer to ADD) |
| RUN | Run a command at build time, creates a layer |
| ENV, ARG | Runtime variables, build-time variables |
| USER | User for later instructions and at runtime |
| EXPOSE | Documents a port, does not publish it |
| ENTRYPOINT, CMD | Executable and default arguments at runtime |
| HEALTHCHECK | Command that reports container health |

**Good practices**

- Pin the base image by version and ideally digest
- Use a .dockerignore to keep .git, data and secrets out of the build context
- Multi-stage builds: compile or install in a builder stage, copy only results to the runtime stage
- Exec form ENTRYPOINT ["python", "-m", "etl"] so the process receives stop signals
- Never put secrets in ARG, ENV or files: use build secret mounts

## Deep Dive

**A production Dockerfile checklist**

Pinned base image. A .dockerignore. Dependency files copied and installed before source code. A lock file for exact versions. Multi-stage build so compilers and build caches do not reach the runtime image. A non-root user. Exec-form ENTRYPOINT. No secrets in any layer. Labels with version and source commit (OCI annotations). A healthcheck for services. Each line has a reason; reviewers should understand why it is there.

**PID 1 and signals**

When Kubernetes or Docker stops a container, it sends SIGTERM to PID 1, waits a grace period (30 seconds by default in Kubernetes), then sends SIGKILL. If PID 1 is a shell started by shell form, the shell may not forward SIGTERM, so your job is killed hard without closing files, releasing locks or committing offsets. Use exec form, or exec in a wrapper script. PID 1 also must reap zombie child processes; if your program spawns subprocesses, add a minimal init such as tini (docker run --init). Handle SIGTERM in long jobs: stop taking work, flush, exit cleanly.

**ENTRYPOINT, CMD and arguments**

ENTRYPOINT defines what runs, CMD gives default arguments. docker run image --date 2026-12-01 replaces CMD. In Kubernetes, command replaces ENTRYPOINT and args replace CMD, a frequent source of confusion. For job images, ENTRYPOINT ["python", "-m", "pipeline"] with CMD ["--help"] makes the image behave like a command-line tool.

**ARG and ENV**

ARG exists only at build time, but its value is visible in the image history, so never pass secrets as ARG. ENV persists into the running container. A common pattern: ARG VERSION, then LABEL and ENV built from it, so the running job can log its version.

**Build secrets**

To install from a private package index, use RUN --mount=type=secret,id=pip_token, which makes the token available as a file only during that RUN. It is not stored in any layer or history. For Git dependencies, use --mount=type=ssh. Both work in CI with BuildKit.

**Cache mounts**

RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt keeps the pip cache between builds on the same builder without adding it to the image. Builds become much faster when only one dependency changes. uv supports this pattern well and installs dependencies faster than pip.

**Non-root and file permissions**

Create a user with a fixed UID, give it ownership of only the directories it writes, and switch with USER. Kubernetes can enforce runAsNonRoot. With bind mounts in development, file ownership between host and container may differ; match UIDs or use named volumes.

**Python specifics**

Set PYTHONDONTWRITEBYTECODE=1 and PYTHONUNBUFFERED=1 so logs appear immediately in docker logs. Install your project as a package (pip install .) so imports work the same as in tests. Use the same Python version as CI. For Spark, start from the official Spark image or the platform's base image and add only your code and Python dependencies.

**Linting**

hadolint checks Dockerfiles for common mistakes (missing version pins, apt without --no-install-recommends, using ADD for local files). Run it in CI with the other linters.

**Graceful shutdown in a job**

```python
import signal

state = {"stop": False, "done": []}

def on_term(signum, frame):
    state["stop"] = True

signal.signal(signal.SIGTERM, on_term)
for batch in range(5):
    if state["stop"]:
        break
    state["done"].append(batch)
    if batch == 2:
        signal.raise_signal(signal.SIGTERM)
print(state["done"], "committed, exiting cleanly")
```

**Output:** [0, 1, 2] committed, exiting cleanly. The job finishes its current batch and stops instead of being killed mid-write.

**Kubernetes command and args against the image**

```python
image = {"entrypoint": ["python", "-m", "pipeline"], "cmd": ["--help"]}

def final(image, command=None, args=None):
    return (command or image["entrypoint"]) + (args if args is not None else ([] if command else image["cmd"]))

print(final(image), final(image, args=["--date", "2026-12-01"]), final(image, command=["bash"]), sep="\n")
```

**Output:** ['python', '-m', 'pipeline', '--help'], then ['python', '-m', 'pipeline', '--date', '2026-12-01'], then ['bash']. Setting command drops both the image's ENTRYPOINT and CMD.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Build without a local Docker | CodeBuild | Cloud Build, buildpacks |
| Lint and scan | Inspector scanning in ECR | Artifact Analysis |

## Examples

**Dockerfile: Python ETL job with multi-stage build (not run here)**

```text
FROM python:3.13-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.13-slim
RUN useradd --create-home etl
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY src/ ./src/
USER etl
ENTRYPOINT ["python", "-m", "src.main"]
CMD ["--date", "today"]
```

**.dockerignore**

```text
.git
.venv
data/
*.env
__pycache__/
```

**Python: ENTRYPOINT plus CMD gives the final command**

```python
entrypoint = ["python", "-m", "src.main"]
cmd = ["--date", "today"]
override = ["--date", "2026-12-01"]
print(" ".join(entrypoint + cmd))
print(" ".join(entrypoint + override))
```

**Output:** python -m src.main --date today, then python -m src.main --date 2026-12-01. Arguments after the image name replace CMD.

**Python: shell form hides signals**

```python
shell_form = ["/bin/sh", "-c", "python -m src.main"]
exec_form = ["python", "-m", "src.main"]
print("PID 1 is", shell_form[0], "| PID 1 is", exec_form[0])
```

**Output:** PID 1 is /bin/sh | PID 1 is python. With shell form, the stop signal goes to the shell and the job may be killed without cleanup.

## Common Pitfalls

- Secrets passed as build arguments, which stay in image history
- apt-get update in one RUN and install in another, which caches an old package list
- Running as root
- Huge build context because there is no .dockerignore

## Interview Questions

**1. ENTRYPOINT or CMD?**

ENTRYPOINT sets the executable, CMD the default arguments, which callers can override.

**2. What is a multi-stage build?**

Several FROM stages in one Dockerfile: build tools stay in early stages, and only results are copied into a small final image.

**3. How do you use a secret during the build?**

A BuildKit secret mount, available only to that RUN and never stored in a layer.

## Interview Answers in Depth

**Review this Dockerfile: FROM python:latest, COPY . ., RUN pip install -r requirements.txt, CMD python main.py.**

**Strong answer:** Unpinned base, so builds are not reproducible. Code copied before dependencies, so every change reinstalls. Full image, large. No .dockerignore, so .git and maybe secrets get in. Runs as root. Shell-form CMD, so signals are not handled. I would pin a slim base, copy requirements first, add a non-root user, use exec form, and possibly multi-stage.

**Follow-up: how do you pass a private index token?** A BuildKit secret mount.

**Why does my job take 30 seconds to stop and lose data?**

**Strong answer:** PID 1 is a shell or the app ignores SIGTERM, so it is killed with SIGKILL after the grace period. Use exec form and handle SIGTERM.

**Trap:** increasing the grace period without fixing signal handling.

**ARG or ENV for a secret?**

**Strong answer:** Neither, both are visible in the image. Use secret mounts at build time and runtime secret injection.

## Links

- Registries and Image Security
- Project Structure and Packaging
