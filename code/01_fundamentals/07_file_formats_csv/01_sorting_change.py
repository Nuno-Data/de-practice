# File Formats: CSV, JSON, Avro, Parquet, ORC: Sorting changes size and skipping

import io, random
import pyarrow as pa, pyarrow.parquet as pq

random.seed(1)
values = [random.randint(1, 1000) for _ in range(200_000)]

def stats(data):
    buf = io.BytesIO()
    pq.write_table(pa.table({"v": data}), buf, row_group_size=20_000)
    meta = pq.ParquetFile(buf).metadata
    groups = [meta.row_group(i).column(0).statistics for i in range(meta.num_row_groups)]
    return buf.tell(), sum(s.min <= 500 <= s.max for s in groups)

(size_a, read_a), (size_b, read_b) = stats(values), stats(sorted(values))
print(read_a, read_b <= 2, size_b < size_a / 5)

# Output: 10 True True. Unsorted, all 10 row groups must be read. Sorted, at most 2, and the file is less than a fifth of the size.
