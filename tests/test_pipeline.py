import csv
import os
import tempfile
import unittest
from pathlib import Path

from config import PipelineConfig
from main import extract_records, write_records


class PipelineTests(unittest.TestCase):
    def test_config_requires_api_url(self):
        with self.assertRaisesRegex(ValueError, "API_URL"):
            PipelineConfig.from_env({})

    def test_config_uses_defaults(self):
        config = PipelineConfig.from_env({"API_URL": "https://example.test/data"})

        self.assertEqual(config.api_url, "https://example.test/data")
        self.assertEqual(config.output_path, Path("output/data.csv"))
        self.assertEqual(config.timeout_seconds, 30)

    def test_extract_records_accepts_list_or_wrapped_payload(self):
        rows = [{"id": 1, "name": "Ada"}]

        self.assertEqual(extract_records(rows), rows)
        self.assertEqual(extract_records({"data": rows}), rows)
        self.assertEqual(extract_records({"results": rows}), rows)

    def test_write_records_creates_csv_with_union_of_fields(self):
        rows = [{"id": 1, "name": "Ada"}, {"id": 2, "email": "grace@example.test"}]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "nested" / "data.csv"
            write_records(rows, output_path)

            with output_path.open(newline="", encoding="utf-8") as handle:
                written = list(csv.DictReader(handle))

        self.assertEqual(
            written,
            [
                {"email": "", "id": "1", "name": "Ada"},
                {"email": "grace@example.test", "id": "2", "name": ""},
            ],
        )


if __name__ == "__main__":
    unittest.main()
