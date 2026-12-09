# Workspaces and Environments: Python: state paths per workspace

def s3_key(workspace, key="data-platform/terraform.tfstate", prefix="env:"):
    return key if workspace == "default" else f"{prefix}/{workspace}/{key}"

print(s3_key("default"), s3_key("feature-123"), sep="\n")

# Output: data-platform/terraform.tfstate, then env:/feature-123/data-platform/terraform.tfstate
