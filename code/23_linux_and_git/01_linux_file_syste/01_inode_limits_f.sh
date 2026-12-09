# Linux File System and Navigation: Inode limits from many tiny files

mkdir small && cd small
for i in $(seq 1 500); do printf "x" > "part-$i.json"; done
ls | wc -l
cat part-*.json | wc -c

# Output: 500 / 500. Five hundred files with one byte each: the data is tiny, but each file costs an inode, a metadata lookup and, in object storage, a request. Compaction into fewer files fixes both.
