# Cloud Run and Cloud Run functions: Python: split a job by task index

items = list(range(10))
task_count = 3
print([items[index::task_count] for index in range(task_count)])

# Output: [[0, 3, 6, 9], [1, 4, 7], [2, 5, 8]]
