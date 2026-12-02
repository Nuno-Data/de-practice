# Apache Hudi: Python: Copy on Write versus Merge on Read (simulation)

base, changes = {1: "Porto", 2: "Faro"}, {2: "Braga"}
copy_on_write = {**base, **changes}
merge_on_read = {"base": base, "log": changes}
snapshot = {**merge_on_read["base"], **merge_on_read["log"]}
print(copy_on_write == snapshot, len(merge_on_read["log"]))

# Output: True 1
