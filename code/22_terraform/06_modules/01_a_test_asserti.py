# Modules: A test assertion like terraform test

def lake_bucket(name, env):
    return {"name": name, "versioning": True, "uniform_access": True, "force_destroy": env != "prod"}

result = lake_bucket("acme-lake-raw-prod", "prod")
assertions = {"versioning enabled": result["versioning"], "no force destroy in prod": not result["force_destroy"]}
print({k: "pass" if v else "fail" for k, v in assertions.items()})

# Output: {'versioning enabled': 'pass', 'no force destroy in prod': 'pass'}. terraform test runs the module and checks assert blocks the same way.
