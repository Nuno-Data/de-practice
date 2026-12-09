# Text Processing: grep, sed, awk: Reconcile two ID lists with comm

printf "1\n2\n3\n5\n" > source_ids.txt
printf "1\n2\n4\n5\n" > target_ids.txt
echo "missing in target: $(comm -23 source_ids.txt target_ids.txt | tr '\n' ' ')"
echo "unexpected in target: $(comm -13 source_ids.txt target_ids.txt | tr '\n' ' ')"

# Output: missing in target: 3 / unexpected in target: 4. A quick reconciliation between a source export and a loaded table.
