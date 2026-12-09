# Bash Scripting: Shell: a safe loader script (tested in Git Bash)

mkdir -p in out
printf "a\n" > in/one.csv
printf "b\nc\n" > in/two.csv
cat > load.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
log() { echo "[$1] ${*:2}"; }
total=0
for f in in/*.csv; do
  n=$(wc -l < "$f")
  total=$((total + n))
  cp "$f" "out/$(basename "$f")"
  log INFO "loaded $f rows=$n"
done
log INFO "total=$total env=${ENV:-dev}"
EOF
bash load.sh

# Output: [INFO] loaded in/one.csv rows=1 / [INFO] loaded in/two.csv rows=2 / [INFO] total=3 env=dev
