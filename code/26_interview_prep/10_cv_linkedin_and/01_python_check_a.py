# CV, LinkedIn and Portfolio: Python: check a CV against a job description

import re

job = "We use Python, SQL, Airflow, dbt, Snowflake and AWS. Kafka is a plus. Terraform experience required."
cv = "Python, SQL, Spark, Airflow, dbt, BigQuery, GCP, Terraform, Docker"
norm = lambda s: {w.lower() for w in re.findall(r"[A-Za-z]+", s)}
tools = ["python", "sql", "airflow", "dbt", "snowflake", "aws", "kafka", "terraform"]
print([t for t in tools if t in norm(job) and t not in norm(cv)])

# Output: ['snowflake', 'aws', 'kafka']. Add these only if true; otherwise mention the closest experience (BigQuery for Snowflake, GCP for AWS) in the summary or cover letter.
