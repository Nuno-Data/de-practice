# Linux File System and Navigation

## Summary

Linux organizes everything in **one tree starting at /**, where devices, processes and configuration also appear as files. Data engineers use the shell daily on servers, containers and CI runners, so moving around, inspecting files and checking disk space must be second nature.

## Key Concepts

| Directory | Contents |
|---|---|
| / | Root of the single tree |
| /home/user | User files, ~ is a shortcut |
| /etc | System configuration |
| /var/log | Logs |
| /tmp | Temporary files, often cleared on reboot |
| /opt, /usr/local | Software installed outside the package manager |
| /usr/bin, /bin | Programs |
| /proc | Live information about processes and the kernel |
| /mnt, /media | Mounted disks |

**Navigation and inspection**

- pwd, cd, cd -, ls -lah, tree
- cat, less, head -n, tail -n, tail -f for growing logs
- find . -name "*.parquet" -mtime -1, locate
- du -sh * for folder sizes, df -h for free disk space
- file to guess a file type, wc -l to count lines

**Paths**

- Absolute paths start at /, relative paths start from the current directory
- . is the current directory, .. the parent
- Hidden files start with a dot (.bashrc, .env)
- Symbolic links (ln -s) point to another path

## Deep Dive

**Why data engineers still need the shell**

Even in a world of managed services, you meet Linux constantly: container images, CI runners, Airflow workers, Spark nodes, bastion hosts, and cloud shells. When a job fails at 3 a.m., the fastest diagnosis is often a few shell commands: is the disk full, did the file arrive, how big is it, what does the first line look like. Interviewers test this with practical questions, not trivia.

**Everything is a file**

Linux exposes most resources as files. Devices live under /dev, process information under /proc (/proc/<pid>/status, /proc/meminfo, /proc/cpuinfo), kernel settings under /proc/sys and /sys. Sockets and pipes appear as special files. This is why the same tools (cat, grep, less) work for logs, configuration and system information. Inside a container, /proc shows the container's view of processes because of the PID namespace.

**Inodes, links and why deleted files still use space**

A file's data and metadata live in an inode; a directory entry is just a name pointing to an inode. Hard links are additional names for the same inode. Symbolic links are small files containing a path. A file is only freed when no name points to it and no process has it open. Classic incident: a log file is deleted to free space, but the disk stays full because the service still holds it open; lsof +L1 shows such files, and restarting the service or truncating the file (: > file) frees the space.

**Disk space: df versus du**

df reports space per mounted file system, du adds up the sizes of files it can see. When df says full and du shows little, suspect deleted-but-open files, files hidden under a mount point, or reserved blocks. Also check inode exhaustion with df -i: millions of tiny files (a common pattern with badly partitioned data or temporary files) can exhaust inodes while bytes remain free.

**Mounts and storage**

Disks, network shares and memory file systems are attached at mount points (mount, lsblk, /etc/fstab). Containers mount volumes at paths. In the cloud, a VM's boot disk is often small; data and temporary directories should be on separate, larger disks. Spark and other engines need fast local disks for spill and shuffle: know where they are mounted (spark.local.dir).

**Finding things efficiently**

find is a small query language: find /data -type f -name "*.csv" -size +100M -mtime -1 finds large CSV files changed in the last day; -exec or -print0 with xargs -0 act on results safely, even with spaces in names. For content, grep -rl "pattern" dir lists matching files. For huge trees, limit depth (-maxdepth) and avoid scanning network mounts.

**Reading big files**

Never open a 20 GB file in an editor. Use head and tail, less (which does not load the whole file), wc -l for lines, and tools that stream. For compressed files, zcat, zless and zgrep work without extracting. For Parquet, use DuckDB or parquet-tools rather than the shell.

**Line endings and encodings**

Files from Windows end lines with CRLF, which breaks bash scripts (bad interpreter errors) and adds \r to the last CSV column. file reports "with CRLF line terminators"; dos2unix or sed 's/\r$//' converts. Encoding issues (Latin-1 versus UTF-8) show as strange characters; file -i and iconv help. Git can normalize line endings with .gitattributes.

**Environment and PATH**

Programs are found through the PATH variable; which and type show which executable runs. Shell configuration in ~/.bashrc and ~/.profile sets variables for interactive shells only, which is why cron jobs and services behave differently: they do not read these files.

**Inode limits from many tiny files**

```bash
mkdir small && cd small
for i in $(seq 1 500); do printf "x" > "part-$i.json"; done
ls | wc -l
cat part-*.json | wc -c
```

**Output:** 500 / 500. Five hundred files with one byte each: the data is tiny, but each file costs an inode, a metadata lookup and, in object storage, a request. Compaction into fewer files fixes both.

**Safe handling of names with spaces**

```bash
mkdir in && touch "in/sales 2026.csv" "in/costs.csv"
find in -name "*.csv" -print0 | xargs -0 -I{} echo "processing: {}" | sort
```

**Output:** processing: in/costs.csv / processing: in/sales 2026.csv. -print0 and xargs -0 keep the space inside one file name.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Shell in the browser | CloudShell | Cloud Shell |
| Connect to a VM without open SSH ports | Systems Manager Session Manager | IAP TCP forwarding, OS Login |
| Linux images | Amazon Linux | Container-Optimized OS, Debian, Ubuntu |

## Examples

**Shell: create, list and measure (tested in Git Bash)**

```bash
mkdir -p lake/raw/2026-12-01 lake/curated
printf "id,amount\n1,10\n2,20\n" > lake/raw/2026-12-01/orders.csv
printf "id,amount\n3,30\n" > lake/raw/2026-12-01/orders_late.csv
find lake -name "*.csv" | sort
cat lake/raw/2026-12-01/*.csv | wc -l
```

**Output:** lake/raw/2026-12-01/orders.csv / lake/raw/2026-12-01/orders_late.csv / 5. Two files, five lines including two headers.

**Shell: newest files and sizes (tested in Git Bash)**

```bash
mkdir logs && cd logs
printf "a\n" > old.log && touch -d "2026-11-01" old.log
printf "bbbbbb\n" > new.log && touch -d "2026-12-01" new.log
ls -t | head -1
du -b new.log | cut -f1
```

**Output:** new.log / 7. ls -t sorts by modification time, du reports bytes (6 letters plus a newline).

**Python: the same search in code**

```python
from pathlib import PurePosixPath

paths = ["lake/raw/2026-12-01/orders.csv", "lake/raw/2026-12-01/_SUCCESS", "lake/curated/orders.parquet"]
print([p for p in paths if PurePosixPath(p).match("lake/raw/*/*.csv")])
```

**Output:** ['lake/raw/2026-12-01/orders.csv']

## Common Pitfalls

- Filling /tmp or the root disk with temporary data and crashing services
- rm -rf with a variable that is empty, for example rm -rf "$DIR/"
- Editing files in /etc without a backup or configuration management
- Windows line endings (CRLF) in scripts copied to Linux

## Interview Questions

**1. Where do you look for logs and configuration?**

/var/log (or journalctl for systemd services) and /etc.

**2. How do you find which folder uses the most disk?**

du -sh * | sort -h in the suspected directory, and df -h for file system usage.

**3. How do you follow a log as it grows?**

tail -f, or tail -F to keep following after log rotation.

## Interview Answers in Depth

**A pipeline fails with "No space left on device". What do you do?**

**Strong answer:** df -h to find the full file system and df -i for inodes. Then du -sh on suspect directories (temp, logs, spill), lsof +L1 for deleted files still open. Free space safely (rotate or truncate logs, clean temp data), restart holders of deleted files, and fix the cause: log rotation, temp cleanup in the job, larger or separate data disks, and disk usage alerts.

**Follow-up: df says 100 percent but du finds little. Why?** Deleted files held open by a process, or files under a mount point.

**How do you look at a 50 GB CSV quickly?**

**Strong answer:** head for the header and sample rows, wc -l for size (or estimate from bytes), tail for the end, and DuckDB to query it directly.

**Trap:** opening it in an editor or pandas without chunking.

**Why does my bash script fail with "bad interpreter"?**

**Strong answer:** Usually Windows CRLF line endings. Convert with dos2unix and enforce LF in .gitattributes.

## Links

- Permissions and Users
- File and Object Storage Ingestion
