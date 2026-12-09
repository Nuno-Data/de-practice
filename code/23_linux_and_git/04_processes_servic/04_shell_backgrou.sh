# Processes, Services and cron: Shell: background job and exit status (tested in Git Bash)

sleep 30 &
pid=$!
kill "$pid"
wait "$pid" || echo "exit code $?"

# Output: exit code 143. 128 plus 15: the process ended because of SIGTERM.
