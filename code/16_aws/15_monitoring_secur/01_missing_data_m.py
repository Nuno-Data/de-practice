# Monitoring, Security and Certification: Missing data must alarm

def alarm(values, limit, missing):
    return any(v > limit if v is not None else missing == "breaching" for v in values)

ages = [10, 12, None, None]
print(alarm(ages, 60, "notBreaching"), alarm(ages, 60, "breaching"))

# Output: False True. The job stopped sending its age metric, and only the second setting notices.
