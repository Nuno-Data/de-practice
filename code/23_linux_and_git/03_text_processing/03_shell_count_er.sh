# Text Processing: grep, sed, awk: Shell: count errors by type (tested in Git Bash)

printf "2026-12-01 INFO start\n2026-12-01 ERROR timeout db\n2026-12-01 ERROR timeout api\n2026-12-01 WARN slow\n2026-12-01 ERROR auth api\n" > app.log
grep -c ERROR app.log
grep ERROR app.log | awk '{print $3}' | sort | uniq -c | sort -rn

# Output: 3 / 2 timeout / 1 auth. Three errors, two of them timeouts.
