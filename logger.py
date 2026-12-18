import json
from datetime import datetime, timezone


def write_errors(errors):
    if not errors:
        return

    with open("veritas_errors.jsonl", "a") as file:
        for error in errors:
            entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                **error
            }

            file.write(json.dumps(entry) + "\n")