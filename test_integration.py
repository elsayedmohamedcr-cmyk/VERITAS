import io
import os
import json
import runpy
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

project = Path(__file__).resolve().parent

mock_data = {
    "resultList": {
        "result": [
            {
                "source": "MED",
                "id": "TEST1",
                "title": "Cancer Research",
                "pubYear": "2025"
            },
            {
                "source": "MED",
                "id": "TEST2",
                "title": "Genetics Research",
                "pubYear": "Unknown"
            }
        ]
    }
}

with tempfile.TemporaryDirectory() as folder:
    original_directory = os.getcwd()

    try:
        os.chdir(folder)

        for attempt in range(2):
            response = io.BytesIO(
                json.dumps(mock_data).encode()
            )

            with patch("urllib.request.urlopen",
                       return_value=response):
                runpy.run_path(
                    str(project / "extract.py"),
                    run_name="__main__"
                )

        connection = sqlite3.connect("veritas.db")

        rows = connection.execute("""
            SELECT article_id, publication_year, status
            FROM articles
            ORDER BY article_id
        """).fetchall()

        connection.close()

        assert rows == [
            ("TEST1", 2025, "ACCEPT"),
            ("TEST2", None, "ERROR")
        ]

        print("PASS: Full ETL Integration")
        print("PASS: Duplicate Prevention")
        print("PASS: Data Validation")

        with open("veritas_errors.jsonl", encoding="utf-8") as file:
            logs = [json.loads(line) for line in file]

        assert len(logs) == 2
        assert all(log["article_id"] == "TEST2" for log in logs)
        assert all("timestamp" in log for log in logs)

        print("PASS: Persistent Error Logging")
        print("PASS: Error History Preserved")

        print("ALL INTEGRATION TESTS PASSED")

    finally:
        os.chdir(original_directory)