# Writing Dockerfiles: Python: shell form hides signals

shell_form = ["/bin/sh", "-c", "python -m src.main"]
exec_form = ["python", "-m", "src.main"]
print("PID 1 is", shell_form[0], "| PID 1 is", exec_form[0])

# Output: PID 1 is /bin/sh | PID 1 is python. With shell form, the stop signal goes to the shell and the job may be killed without cleanup.
