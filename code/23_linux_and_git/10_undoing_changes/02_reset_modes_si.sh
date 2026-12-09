# Undoing Changes and Resolving Conflicts: reset modes side by side

git init -q -b main repo && cd repo
echo 1 > f && git add . && git commit -qm one
for mode in soft mixed hard; do echo 2 > f && git commit -qam two && git reset -q --$mode HEAD~1 && echo "$mode: $(git status --short | tr -d '\n') $(cat f)"; git checkout -q -- f 2>/dev/null || true; git reset -q --hard; done

# Output: soft: M  f 2 / mixed:  M f 2 / hard:  1. Soft keeps the change staged, mixed keeps it unstaged, hard discards it.
