# Bash Scripting: Unquoted variables split file names

touch "sales 2026.csv"
f="sales 2026.csv"
bash -c 'echo "unquoted args: $#"' _ $f
bash -c 'echo "quoted args: $#"' _ "$f"

# Output: unquoted args: 2 / quoted args: 1. Without quotes the name is split into two arguments, and commands act on files that do not exist.
