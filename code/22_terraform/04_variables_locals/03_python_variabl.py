# Variables, Locals and Outputs: Python: variable precedence

sources = [("TF_VAR_env", {"env": "dev", "region": "eu-west-1"}), ("terraform.tfvars", {"env": "test"}), ("b.auto.tfvars", {"region": "eu-central-1"}), ("-var", {"env": "prod"})]
final = {}
for _, values in sources:
    final.update(values)
print(final)

# Output: {'env': 'prod', 'region': 'eu-central-1'}. Command-line values win over files, files over environment variables.
