# Privacy and GDPR: Erasure is complete only after file cleanup

files = {"f1": {"u7", "u8"}, "f2": {"u9"}}
after_delete = {"f3": {"u8"}, "f2": {"u9"}}
old_files_kept = {**files, **after_delete}
print("u7" in set().union(*after_delete.values()), "u7" in set().union(*old_files_kept.values()))

# Output: False True. The current table has no u7, but the old file still does until vacuum.
