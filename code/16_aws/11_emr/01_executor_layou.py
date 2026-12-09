# EMR: Executor layout

def layout(cores, mem_gb, per_exec=5, overhead=0.10):
    execs = (cores - 1) // per_exec
    total = (mem_gb - 8) / execs
    return execs, round(total / (1 + overhead), 1), round(total - total / (1 + overhead), 1)

print(layout(16, 128))

# Output: (3, 36.4, 3.6). Executors per node, heap GB and overhead GB, leaving 8 GB and one core to the system.
