# Bash Scripting: Shell: cleanup with trap (tested in Git Bash)

bash -c 'tmp=$(mktemp -d); trap "rm -rf \"$tmp\"; echo cleaned" EXIT; touch "$tmp/part"; exit 3' || echo "exit $?"

# Output: cleaned / exit 3. The temporary directory is removed even when the script fails.
