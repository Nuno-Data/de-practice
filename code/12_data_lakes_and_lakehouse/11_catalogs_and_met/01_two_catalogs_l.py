# Catalogs and Metastores: Two catalogs lose a commit

start = "meta-5"
pointer = {"glue": start, "other": start}
files = {"meta-5": {"a"}, "meta-6-from-glue": {"a", "b"}, "meta-6-from-other": {"a", "c"}}

def commit(catalog, expected, new):
    if pointer[catalog] != expected:
        return False
    pointer[catalog] = new
    return True

print(commit("glue", start, "meta-6-from-glue"), commit("other", start, "meta-6-from-other"))
print(sorted(files[pointer["glue"]]), sorted(files[pointer["other"]]))

# Output: True True, then ['a', 'b'] ['a', 'c']. Both commits succeed and neither table contains everything.
