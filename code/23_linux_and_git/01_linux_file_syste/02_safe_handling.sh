# Linux File System and Navigation: Safe handling of names with spaces

mkdir in && touch "in/sales 2026.csv" "in/costs.csv"
find in -name "*.csv" -print0 | xargs -0 -I{} echo "processing: {}" | sort

# Output: processing: in/costs.csv / processing: in/sales 2026.csv. -print0 and xargs -0 keep the space inside one file name.
