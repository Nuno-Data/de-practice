# dbt Core vs dbt Cloud: One task or many in the orchestrator

models, failed, minutes_each, overhead_s = 200, 1, 1.5, 12
rerun_all = models * minutes_each
per_task_overhead = models * overhead_s / 60
print(rerun_all, failed * minutes_each, per_task_overhead)

# Output: 300.0 1.5 40.0. Model-minutes to repeat all, to repeat one, and the extra task-start minutes of one task per model.
