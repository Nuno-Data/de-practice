# Managed Service for Apache Spark (formerly Dataproc): Does the filter push down?

simple = {"=", ">", "<", ">=", "<=", "in", "is null", "and"}
def pushed(ops):
    return all(op in simple for op in ops)
print(pushed(["=", "and", ">="]), pushed(["=", "and", "python_udf"]))

# Output: True False. A model of the rule: check the real scan node in the plan.
