# Linux File System and Navigation: Shell: newest files and sizes (tested in Git Bash)

mkdir logs && cd logs
printf "a\n" > old.log && touch -d "2026-11-01" old.log
printf "bbbbbb\n" > new.log && touch -d "2026-12-01" new.log
ls -t | head -1
du -b new.log | cut -f1

# Output: new.log / 7. ls -t sorts by modification time, du reports bytes (6 letters plus a newline).
