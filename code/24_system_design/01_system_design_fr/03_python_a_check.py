# System Design Framework: Python: a checklist so nothing is forgotten

covered = {"requirements", "estimates", "ingestion", "storage", "processing", "serving", "monitoring"}
must = ["requirements", "estimates", "ingestion", "storage", "processing", "serving", "orchestration", "data quality", "security", "monitoring", "cost", "failure handling"]
print([m for m in must if m not in covered])

# Output: ['orchestration', 'data quality', 'security', 'cost', 'failure handling']. The parts candidates most often skip.
