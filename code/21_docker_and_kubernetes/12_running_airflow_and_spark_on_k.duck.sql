-- Running Airflow and Spark on Kubernetes

-- SQL: task duration per executor type
CREATE TABLE runs AS SELECT * FROM (VALUES ('k8s', 'extract', 45, 30), ('k8s', 'load', 40, 120), ('celery', 'extract', 2, 30), ('celery', 'load', 2, 120)) AS t(executor, task, startup_s, work_s);
SELECT executor, SUM(startup_s) AS startup, SUM(startup_s + work_s) AS total FROM runs GROUP BY executor ORDER BY executor;
-- Result: celery 4 and 154, k8s 85 and 235. Pod startup adds overhead, which matters for many short tasks. Illustrative numbers.
