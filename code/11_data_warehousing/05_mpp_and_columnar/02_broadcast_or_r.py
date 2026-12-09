# MPP and Columnar Execution: Broadcast or redistribute

def moved_gb(fact_gb, dim_gb, workers):
    return {"broadcast": dim_gb * workers, "redistribute": fact_gb + dim_gb}

for dim in (0.1, 80):
    m = moved_gb(1000, dim, 20)
    print(m, min(m, key=m.get))

# Output: the small dimension broadcasts 2.0 GB against 1000.1. The 80 GB one would broadcast 1600 GB, so redistribution of 1080 GB wins.
