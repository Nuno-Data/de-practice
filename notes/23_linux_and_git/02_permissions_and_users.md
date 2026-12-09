# Permissions and Users

## Summary

Every file has an **owner, a group and permissions for owner, group and others**: read, write and execute. Processes run as users, so permissions decide what a job can read and change. Least privilege on servers means services run as their own unprivileged users.

## Key Concepts

| Symbol | Octal | On files | On directories |
|---|---|---|---|
| r | 4 | Read content | List names |
| w | 2 | Change content | Create, delete, rename entries |
| x | 1 | Run as a program | Enter the directory |

**Common modes**

- 644 rw-r--r-- normal files, 755 rwxr-xr-x programs and directories
- 600 rw------- private keys and secrets, 700 private directories
- umask 022 gives new files 644 and new directories 755

**Commands**

- chmod 640 file, chmod u+x script.sh, chown etl:data file
- id, whoami, groups, sudo -u etl command
- useradd, usermod -aG data etl, passwd

**Special bits**

- setuid and setgid run a program as its owner or group
- Sticky bit on /tmp: only owners can delete their files
- setgid on a shared directory: new files inherit the group

## Deep Dive

**How Linux decides access**

Each process runs with a user ID and group IDs. For each file, the kernel checks: if the process user owns the file, owner bits apply; else if one of its groups matches the file group, group bits apply; else the others bits. Only one class applies, so an owner with fewer rights than the group is still limited by the owner bits. root (UID 0) bypasses most checks, which is why running as root is dangerous.

**Directories are lists of names**

Read on a directory allows listing names, execute allows entering and accessing files by name, write allows creating, deleting and renaming entries. Consequence: you can delete a file you cannot write to if you can write to its directory. The sticky bit (like on /tmp, mode 1777) restricts deletion to file owners. To reach /srv/lake/raw/file.csv, a process needs execute on every directory in the path.

**Service users and least privilege**

Pipelines and services should run as dedicated system users without login shells (nologin), owning only their working directories. Configuration and secrets readable only by that user (mode 600 or 640 with a dedicated group). If the job is compromised, the damage stays inside what that user can touch. In containers, the same idea: a non-root user in the Dockerfile and runAsNonRoot in Kubernetes.

**Shared directories for teams**

Use a group for the team, setgid on the directory (chmod 2770) so new files inherit the group, and a umask of 002 for team members so files are group writable. For finer rules, POSIX ACLs (setfacl, getfacl) grant specific users or groups access without changing ownership. Default ACLs on directories apply to new files.

**sudo**

sudo runs commands as another user (usually root) after authorization configured in /etc/sudoers (edit with visudo). Grant specific commands to specific groups rather than full root. Every sudo use is logged. sudo -u etl runs a command as the service user, handy to reproduce permission problems exactly as the job sees them.

**Special bits**

setuid on an executable makes it run with its owner's privileges (passwd uses this to change /etc/shadow). It is a classic attack vector, so avoid custom setuid programs. setgid on directories was covered above. Capabilities (setcap) grant specific root powers, like binding to ports below 1024, without full root.

**Ownership in containers and mounts**

Files created by a container as UID 1000 appear on the host as whatever user has UID 1000 there, because the kernel only knows numbers. That is why bind mounts lead to permission errors. Kubernetes fsGroup sets group ownership of volumes for pods. Network and object storage (S3, GCS, NFS with root squash) have their own permission models that do not map neatly to file modes.

**SSH key permissions**

ssh refuses private keys readable by others ("UNPROTECTED PRIVATE KEY FILE"). ~/.ssh should be 700 and keys 600. This is a common first-day problem on new servers or after copying keys from Windows.

**Which permission class applies**

```python
def can_write(proc_uid, proc_gids, f_uid, f_gid, mode):
    if proc_uid == 0:
        return True
    if proc_uid == f_uid:
        return bool(mode & 0o200)
    if f_gid in proc_gids:
        return bool(mode & 0o020)
    return bool(mode & 0o002)

print(can_write(1000, {100}, 1000, 100, 0o470), can_write(1001, {100}, 1000, 100, 0o470), can_write(0, set(), 1000, 100, 0o400))
```

**Output:** False True True. The owner gets only the owner bits (read), even though the group may write. Root bypasses the check.

**umask for a shared team directory**

```python
for umask in (0o022, 0o002, 0o077):
    print(oct(umask), oct(0o666 & ~umask), oct(0o777 & ~umask))
```

**Output:** 0o22 0o644 0o755 / 0o2 0o664 0o775 / 0o77 0o600 0o700. umask 002 makes new files group writable for team directories, 077 keeps them private.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Linux user access managed centrally | Session Manager with IAM, EC2 Instance Connect | OS Login with IAM |
| Object storage permissions | IAM and bucket policies, not file modes | IAM, not file modes |

## Examples

**Python: octal to rwx**

```python
import stat

for mode in (0o644, 0o755, 0o600, 0o640):
    print(oct(mode), stat.filemode(stat.S_IFREG | mode))
```

**Output:** 0o644 -rw-r--r-- / 0o755 -rwxr-xr-x / 0o600 -rw------- / 0o640 -rw-r-----

**Python: umask**

```python
umask = 0o022
print(oct(0o666 & ~umask), oct(0o777 & ~umask))
```

**Output:** 0o644 0o755. Files start from 666 and directories from 777, and umask removes bits.

**Shell: users and a shared directory (not run here)**

```text
sudo groupadd data
sudo useradd --system --gid data --shell /usr/sbin/nologin etl
sudo mkdir -p /srv/lake && sudo chown etl:data /srv/lake
sudo chmod 2770 /srv/lake
sudo -u etl touch /srv/lake/test && ls -l /srv/lake
```

## Common Pitfalls

- chmod 777 to "fix" a permission error
- Private SSH keys with loose permissions, which ssh refuses to use
- Running pipelines as root
- Forgetting that new group membership applies only after logging in again

## Interview Questions

**1. What does chmod 750 mean?**

Owner read, write, execute. Group read and execute. Others nothing.

**2. Why should a job not run as root?**

A bug or compromise could change anything on the machine. A dedicated user limits the damage.

**3. What does x mean on a directory?**

Permission to enter it and access entries by name.

## Interview Answers in Depth

**Your job gets "Permission denied" writing to /data/output. How do you investigate?**

**Strong answer:** Check which user the job runs as (id, or the service or pod configuration), then ls -ld on /data/output and every parent directory for execute rights, ownership and group, ACLs with getfacl, and whether the path is a read-only mount. Reproduce with sudo -u jobuser touch. Fix by adjusting ownership or group membership, not by chmod 777.

**Follow-up: it works in a container locally but not in Kubernetes. Why?** Different UID or a volume owned by root: set runAsUser and fsGroup.

**How do you give a team shared write access to a directory?**

**Strong answer:** A group, chgrp, setgid bit on the directory, group write permission, umask 002 or default ACLs.

**Trap:** making the directory world writable.

**Why not run the ETL as root?**

**Strong answer:** Any bug or compromise could change the whole system. A dedicated user limits damage and makes access explicit.

## Links

- Access Control: RBAC and ABAC
- SSH and Networking Commands
