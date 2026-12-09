# ConfigMaps, Secrets and Storage: Rollout on config change

import hashlib, json

def checksum(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:8]

old = {"BATCH_SIZE": "5000"}
new = {"BATCH_SIZE": "8000"}
print(checksum(old) != checksum(new), checksum(old) == checksum(dict(old)))

# Output: True True. A changed config changes the annotation, which changes the pod template and triggers a rolling restart.
