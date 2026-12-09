# Providers and Resources: Ordering with a hidden dependency

from graphlib import TopologicalSorter

refs = {"dataset": set(), "job": {"dataset"}}
hidden = {"dataset": {"bigquery_api_enabled"}, "bigquery_api_enabled": set()}
without = list(TopologicalSorter(refs).static_order())
with_dep = list(TopologicalSorter({**refs, **hidden}).static_order())
print(without[0], "|", with_dep[0])

# Output: dataset | bigquery_api_enabled. Without depends_on, Terraform could create the dataset before the API is enabled and fail.
