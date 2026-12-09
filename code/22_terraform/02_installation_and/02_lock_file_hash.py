# Installation and Core Workflow: Lock file hashes per platform

lock = {"registry.terraform.io/hashicorp/google": {"version": "7.5.0", "platforms": {"windows_amd64"}}}
ci_platform = "linux_amd64"
ok = ci_platform in lock["registry.terraform.io/hashicorp/google"]["platforms"]
print("checksum ok" if ok else "init fails: run terraform providers lock for linux_amd64")

# Output: init fails: run terraform providers lock for linux_amd64. Illustrative version number; the point is the missing platform hash.
