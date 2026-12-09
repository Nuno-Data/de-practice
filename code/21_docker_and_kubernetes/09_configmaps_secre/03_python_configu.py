# ConfigMaps, Secrets and Storage: Python: configuration precedence

image_default = {"LOG_LEVEL": "INFO", "BATCH": "1000"}
configmap = {"BATCH": "5000"}
pod_env = {"LOG_LEVEL": "DEBUG"}
print({**image_default, **configmap, **pod_env})

# Output: {'LOG_LEVEL': 'DEBUG', 'BATCH': '5000'}. Later sources override earlier ones, like explicit env over envFrom in a pod.
