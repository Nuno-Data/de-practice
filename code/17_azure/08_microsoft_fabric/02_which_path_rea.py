# Microsoft Fabric and OneLake: Which path reads the files

paths = {"sql_endpoint": {"rls": True}, "semantic_model": {"rls": True}, "onelake_files": {"rls": False}}
granted = {"semantic_model", "onelake_files"}
print([p for p in sorted(granted) if not paths[p]["rls"]])

# Output: ['onelake_files']. In this invented setup row security is avoided by file access.
