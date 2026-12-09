# Azure Databricks: Jobs or all-purpose

dbus, rate_job, rate_all = 1000, 0.30, 0.55
print(dbus * rate_job, dbus * rate_all, round((1 - rate_job / rate_all) * 100))

# Output: 300.0 550.0 45. With invented rates 45 percent less for the same work.
