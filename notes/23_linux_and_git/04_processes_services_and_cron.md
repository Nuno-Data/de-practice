# Processes, Services and cron

## Summary

A running program is a **process** with an ID, an owner and resource use. **Services** are long-running processes managed by systemd. **cron** runs commands on a schedule. Knowing how to find, stop and schedule processes is essential when a job hangs or a server is slow.

## Key Concepts

| Command | Use |
|---|---|
| ps aux, ps -ef | List processes |
| top, htop | Live CPU and memory use |
| pgrep -f, pkill -f | Find or signal processes by command line |
| kill PID, kill -9 PID | Send SIGTERM (polite), SIGKILL (forced) |
| nohup cmd &, jobs, fg, bg | Background jobs |
| systemctl status, start, stop, restart, enable | Manage services |
| journalctl -u name -f | Service logs |
| free -h, uptime, vmstat | Memory and load |

**Signals**

- SIGTERM 15: please stop, the program can clean up
- SIGKILL 9: stop immediately, no cleanup
- SIGHUP 1: often reload configuration
- SIGINT 2: Ctrl+C

**cron syntax**

- Five fields: minute, hour, day of month, month, day of week, then the command
- 0 2 * * * at 02:00 daily, */15 * * * * every 15 minutes, 0 6 * * 1-5 weekdays at 06:00
- crontab -e edits, crontab -l lists
- cron uses the server time zone and a minimal environment

## Deep Dive

**Processes and their states**

Every process has a PID, a parent (PPID), a user, a state and resource use. States in ps and top: R running, S sleeping (waiting for something), D uninterruptible sleep (usually disk or network I/O; many D processes mean storage trouble), Z zombie (finished, parent has not collected its exit code), T stopped. Load average counts runnable and D-state processes over 1, 5 and 15 minutes: compare with the number of CPU cores; a load of 16 on 4 cores means queuing.

**Memory**

free -h shows used, free, buffers and cache. Linux uses spare memory as file cache, so "free" is often low and that is fine; look at "available". When memory runs out, the kernel's OOM killer picks a process to kill and logs it (dmesg, journalctl -k). Swap usage with high swap-in and swap-out rates (vmstat) means the machine is thrashing. Java and Spark processes need explicit heap settings, because the JVM does not use memory beyond its limits even if the machine has more.

**Signals and graceful shutdown**

kill sends signals; SIGTERM lets a program clean up (close files, release locks, commit offsets), SIGKILL ends it immediately. Systemd, Docker and Kubernetes send SIGTERM first and SIGKILL after a timeout. Write long-running jobs to handle SIGTERM. Exit codes above 128 mean "killed by signal number code minus 128": 137 is SIGKILL (often the OOM killer), 143 is SIGTERM.

**systemd services**

A unit file in /etc/systemd/system describes how to run a service: ExecStart, User, WorkingDirectory, Environment or EnvironmentFile, Restart=on-failure, resource limits (MemoryMax, CPUQuota). systemctl enable makes it start at boot; journalctl -u name shows logs with timestamps and restarts. systemd timers are an alternative to cron with logging, dependencies, randomized delays and catch-up of missed runs (Persistent=true).

**cron details that bite**

cron runs with a minimal environment: a short PATH, no shell configuration, a different working directory. Use absolute paths, set variables in the script, and redirect output to a log. Percent signs in crontab lines must be escaped (\%). Times use the system time zone unless CRON_TZ is set, and daylight saving changes can skip or repeat jobs scheduled between 01:00 and 03:00. Day of month and day of week combined use OR, not AND, a surprising rule. Overlapping runs need a lock (flock -n).

**Background work and sessions**

Commands started in an SSH session die when it disconnects unless run with nohup, in tmux or screen, or as a service. tmux is the practical choice for long manual tasks such as a backfill you want to watch.

**Diagnosing a stuck job**

Check whether it uses CPU (top), is waiting on I/O (state D, iostat), or is blocked on the network (ss shows connections). strace -p PID shows the system calls it is making (for example stuck reading a socket). For Python, py-spy dump --pid shows the current stack without stopping the process; for the JVM, jstack.

**From cron to orchestration**

cron is fine for one independent task. Data pipelines need dependencies, retries with backoff, backfills by date, alerting, history and lineage, which is why teams move to Airflow, Dagster or cloud schedulers. Knowing the limits of cron is a common interview topic.

**Exit codes reveal the signal**

```bash
sleep 30 & p1=$!
sleep 30 & p2=$!
sleep 1
kill -TERM "$p1"; kill -KILL "$p2"
wait "$p1" || echo "TERM: $?"
wait "$p2" || echo "KILL: $?"
```

**Output:** TERM: 143 / KILL: 137. 128 plus the signal number: 137 in a container usually means it was killed for memory.

**Preventing overlapping runs with a lock**

```python
import os, tempfile

lock_path = os.path.join(tempfile.mkdtemp(), "orders.lock")

def try_lock(path):
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False

print(try_lock(lock_path), try_lock(lock_path))
os.remove(lock_path)
print(try_lock(lock_path))
```

**Output:** True False / True. The second run finds the lock and skips, like flock -n in a crontab. Release the lock in a finally block or trap.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Scheduled jobs without servers | EventBridge Scheduler | Cloud Scheduler |
| Process and system metrics | CloudWatch agent | Ops Agent |
| Run commands on many VMs | Systems Manager Run Command | OS Config, gcloud compute ssh |

## Examples

**Python: does a cron expression match a time**

```python
from datetime import datetime

def field_ok(expr, value):
    if expr == "*":
        return True
    if expr.startswith("*/"):
        return value % int(expr[2:]) == 0
    if "-" in expr:
        lo, hi = map(int, expr.split("-"))
        return lo <= value <= hi
    return value in {int(x) for x in expr.split(",")}

def matches(cron, t):
    m, h, dom, mon, dow = cron.split()
    return all([field_ok(m, t.minute), field_ok(h, t.hour), field_ok(dom, t.day), field_ok(mon, t.month), field_ok(dow, t.isoweekday() % 7)])

t = datetime(2026, 12, 4, 6, 0)
print(matches("0 6 * * 1-5", t), matches("0 6 * * 0,6", t), matches("*/15 * * * *", t))
```

**Output:** True False True. 4 December 2026 is a Friday, so the weekday schedule runs.

**Shell: background job and exit status (tested in Git Bash)**

```bash
sleep 30 &
pid=$!
kill "$pid"
wait "$pid" || echo "exit code $?"
```

**Output:** exit code 143. 128 plus 15: the process ended because of SIGTERM.

**crontab with logging and locking (not run here)**

```text
CRON_TZ=Europe/Lisbon
0 2 * * * flock -n /tmp/orders.lock /opt/etl/run_orders.sh >> /var/log/etl/orders.log 2>&1
```

## Common Pitfalls

- kill -9 first, so the job cannot clean up locks or partial files
- cron jobs failing silently because output goes nowhere
- Assuming cron has your PATH and environment variables
- Overlapping cron runs when a job takes longer than its interval

## Interview Questions

**1. A server is slow. What do you check first?**

uptime and top for load and CPU, free -h for memory and swap, df -h for disk, then which process is responsible.

**2. What is the difference between SIGTERM and SIGKILL?**

SIGTERM asks the process to stop and can be handled, SIGKILL cannot be caught.

**3. Why is cron not enough for pipelines?**

No dependencies, retries, backfills, alerting or history: an orchestrator provides them.

## Interview Answers in Depth

**A nightly cron job did not run, or ran but did nothing. How do you investigate?**

**Strong answer:** Check the cron log (grep CRON in syslog or journalctl -u cron), whether the crontab is installed for the right user, the time zone, and the job's own log. Then environment issues: PATH, missing variables, relative paths, permissions, and percent signs. Run the exact command with env -i and the cron user to reproduce.

**Follow-up: how would you prevent this?** Log output, alert on failures and on missing runs (dead man's switch), use locks, or move it to an orchestrator.

**What does exit code 137 tell you?**

**Strong answer:** The process got SIGKILL, often from the OOM killer or a container memory limit. Check dmesg or the container status.

**Trap:** retrying without increasing memory or fixing the cause.

**How do you keep a long backfill running after you disconnect?**

**Strong answer:** Run it in tmux or as a service or orchestrated task, not in a plain SSH session.

## Links

- What Orchestration Solves
- Jobs, CronJobs and Resource Limits
