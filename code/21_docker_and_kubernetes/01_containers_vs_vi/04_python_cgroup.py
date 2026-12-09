# Containers vs Virtual Machines: Python: cgroup-style memory limit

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

# Output: allocation 4 -> OOMKilled at 570 MB. The kernel kills the process when it passes its memory limit.
