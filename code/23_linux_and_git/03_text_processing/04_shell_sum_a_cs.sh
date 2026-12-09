# Text Processing: grep, sed, awk: Shell: sum a CSV column and fix values (tested in Git Bash)

printf "id,country,amount\n1,PT,10.5\n2,ES,20\n3,PT,4.5\n" > sales.csv
tail -n +2 sales.csv | awk -F, '{s[$2]+=$3} END {for (c in s) print c, s[c]}' | sort
sed 's/,PT,/,Portugal,/' sales.csv | sed -n '2p'

# Output: ES 20 / PT 15 / 1,Portugal,10.5. awk groups and sums, sed replaces text.
