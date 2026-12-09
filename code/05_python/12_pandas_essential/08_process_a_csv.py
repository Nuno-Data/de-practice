# pandas Essentials: Process a CSV in chunks

import io
import pandas as pd

data = io.StringIO("total\n" + "\n".join(str(n) for n in range(10)))
print(sum(chunk["total"].sum() for chunk in pd.read_csv(data, chunksize=4)))

# Output: 45
