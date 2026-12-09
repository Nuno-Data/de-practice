# Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native: Must-haves before scores

tools = {"A": {"backfill": True, "tenancy": True, "score": 7}, "B": {"backfill": False, "tenancy": True, "score": 9}, "C": {"backfill": True, "tenancy": True, "score": 6}}
must = ("backfill", "tenancy")
valid = {n: t["score"] for n, t in tools.items() if all(t[m] for m in must)}
print(max(valid, key=valid.get), sorted(valid))

# Output: A ['A', 'C']. B has the best score and fails a requirement.
