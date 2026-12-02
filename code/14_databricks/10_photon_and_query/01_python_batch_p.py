# Photon and Query Optimization: Python: batch processing idea

import pyarrow as pa
import pyarrow.compute as pc

values = pa.array([10, -1, 20, None])
print(pc.sum(pc.filter(values, pc.greater(values, 0))).as_py())

# Output: 30
