# Error Handling and Logging: Write structured logs

import io, json, logging

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "run_id": getattr(record, "run_id", None),
        })

stream = io.StringIO()
handler = logging.StreamHandler(stream)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("pipeline")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.info("loaded %d rows", 25, extra={"run_id": "r1"})
print(stream.getvalue().strip())

# Output: {"level": "INFO", "message": "loaded 25 rows", "run_id": "r1"}
