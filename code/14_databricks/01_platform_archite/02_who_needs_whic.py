# Platform Architecture: Who needs which path?

paths = {"command": ["user", "control plane", "driver"], "table bytes": ["storage", "executors"], "displayed result": ["driver", "control plane", "user"]}
print([name for name, path in paths.items() if "control plane" in path])

# Output: ['command', 'displayed result']
