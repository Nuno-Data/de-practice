# Docker Compose: Merging compose files

base = {"etl": {"image": "etl:dev", "environment": {"LOG_LEVEL": "INFO", "DB_HOST": "postgres"}}}
ci = {"etl": {"environment": {"LOG_LEVEL": "DEBUG"}}}

def merge(a, b):
    return {k: merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in {**a, **b}.items()}

print(merge(base, ci))

# Output: {'etl': {'image': 'etl:dev', 'environment': {'LOG_LEVEL': 'DEBUG', 'DB_HOST': 'postgres'}}}. Override files change only what they mention.
