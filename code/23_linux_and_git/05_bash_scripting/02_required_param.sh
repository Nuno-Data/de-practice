# Bash Scripting: Required parameters and atomic writes

cat > export.sh <<'EOF'
set -euo pipefail
: "${TARGET:?TARGET must be set}"
tmp=$(mktemp "$TARGET.XXXX")
printf "id\n1\n2\n" > "$tmp"
mv "$tmp" "$TARGET"
echo "wrote $(wc -l < "$TARGET") lines"
EOF
bash export.sh 2>&1 | sed 's/.*: //' || true
TARGET=out.csv bash export.sh

# Output: TARGET must be set / wrote 3 lines. The script refuses to run without its input, and readers never see a half-written file because mv replaces it in one step.
