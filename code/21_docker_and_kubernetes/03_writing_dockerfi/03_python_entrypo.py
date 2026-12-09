# Writing Dockerfiles: Python: ENTRYPOINT plus CMD gives the final command

entrypoint = ["python", "-m", "src.main"]
cmd = ["--date", "today"]
override = ["--date", "2026-12-01"]
print(" ".join(entrypoint + cmd))
print(" ".join(entrypoint + override))

# Output: python -m src.main --date today, then python -m src.main --date 2026-12-01. Arguments after the image name replace CMD.
