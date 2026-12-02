# EMR: Python: choose a deployment

def choose(custom, kubernetes):
    return "EMR on EKS" if kubernetes else "EMR on EC2" if custom else "compare EMR Serverless and Glue"

print(choose(False, True), "|", choose(False, False))

# Output: EMR on EKS | compare EMR Serverless and Glue
