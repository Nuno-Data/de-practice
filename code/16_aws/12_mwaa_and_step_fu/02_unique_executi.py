# MWAA and Step Functions: Unique execution names

started = set()

def start(name):
    if name in started:
        return "ExecutionAlreadyExists"
    started.add(name)
    return "started"

print(start("sales-2026-01-10"), start("sales-2026-01-10"))

# Output: started ExecutionAlreadyExists
