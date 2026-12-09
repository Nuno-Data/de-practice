# Containers vs Virtual Machines: Seeing namespaces from a process

namespaces = ["pid", "net", "mnt", "uts", "ipc", "user", "cgroup"]
host = {ns: f"{ns}:[4026531{i:03d}]" for i, ns in enumerate(namespaces)}
container = {**host, "pid": "pid:[4026532201]", "net": "net:[4026532204]", "mnt": "mnt:[4026532199]", "uts": "uts:[4026532200]"}
print(sorted(ns for ns in namespaces if host[ns] != container[ns]))

# Output: ['mnt', 'net', 'pid', 'uts']. A simulation of /proc/self/ns: the container differs in some namespaces and shares the rest with the host, depending on configuration.
