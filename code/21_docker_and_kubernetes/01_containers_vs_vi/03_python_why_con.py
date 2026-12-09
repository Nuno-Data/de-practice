# Containers vs Virtual Machines: Python: why containers start faster

vm = {"boot_os": 30.0, "start_app": 2.0}
container = {"create_namespaces": 0.05, "start_app": 2.0}
print(sum(vm.values()), sum(container.values()), round(sum(vm.values()) / sum(container.values()), 1))

# Output: 32.0 2.05 15.6. Illustrative seconds: the container skips booting an operating system.
