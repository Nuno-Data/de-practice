# Project Ideas: Python: choose projects that cover the skills you need

wanted = {"python": 9, "sql": 10, "airflow": 6, "dbt": 5, "spark": 6, "kafka": 4, "aws": 7, "terraform": 3}
projects = {"api_to_warehouse": {"python", "sql", "airflow", "aws"}, "dbt_model": {"sql", "dbt"}, "spark_lakehouse": {"python", "spark", "aws"}, "kafka_stream": {"python", "kafka"}, "terraform_platform": {"aws", "terraform"}}
chosen, covered = [], set()
for _ in range(3):
    best = max(projects, key=lambda p: sum(wanted[s] for s in projects[p] - covered))
    chosen.append(best)
    covered |= projects.pop(best)
print(chosen, sorted(set(wanted) - covered))

# Output: ['api_to_warehouse', 'spark_lakehouse', 'dbt_model'] ['kafka', 'terraform']. A greedy choice of three projects covers the most-demanded skills; Kafka and Terraform would come next.
