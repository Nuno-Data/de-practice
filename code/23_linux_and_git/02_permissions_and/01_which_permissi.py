# Permissions and Users: Which permission class applies

def can_write(proc_uid, proc_gids, f_uid, f_gid, mode):
    if proc_uid == 0:
        return True
    if proc_uid == f_uid:
        return bool(mode & 0o200)
    if f_gid in proc_gids:
        return bool(mode & 0o020)
    return bool(mode & 0o002)

print(can_write(1000, {100}, 1000, 100, 0o470), can_write(1001, {100}, 1000, 100, 0o470), can_write(0, set(), 1000, 100, 0o400))

# Output: False True True. The owner gets only the owner bits (read), even though the group may write. Root bypasses the check.
