# Airflow Architecture: Parse load in numbers

files, seconds, processes, interval = 300, 2.0, 4, 30
print(files * seconds / processes, files * 0.1 / processes, interval)

# Output: 150.0 7.5 30. With 2 seconds per file a full pass takes 150 seconds instead of the 30 wanted. With 0.1 it takes 7.5.
