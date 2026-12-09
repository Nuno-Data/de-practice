# Processes, Services and cron: Exit codes reveal the signal

sleep 30 & p1=$!
sleep 30 & p2=$!
sleep 1
kill -TERM "$p1"; kill -KILL "$p2"
wait "$p1" || echo "TERM: $?"
wait "$p2" || echo "KILL: $?"

# Output: TERM: 143 / KILL: 137. 128 plus the signal number: 137 in a container usually means it was killed for memory.
