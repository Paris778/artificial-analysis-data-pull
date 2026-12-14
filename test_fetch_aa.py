import json
import os
import tempfile
import unittest
from pathlib import Path

from fetch_aa import Model, write_outputs


class WriteOutputsTests(unittest.TestCase):
    def test_writes_trimmed_json_and_preserves_raw_export(self) -> None:
        model: Model = {
            "name": "Example",
            "release_date": "",
            "optional": None,
            "empty_object": {},
            "empty_list": [],
            "evaluations": {
                "artificial_analysis_intelligence_index": 0,
                "missing_index": None,
            },
            "pricing": {"free": False, "empty": "   "},
            "details": [{"value": "kept", "unused": None}, None, {}],
        }
        original_directory = Path.cwd()

        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                write_outputs([model])

                raw = json.loads(
                    Path("aa_models_raw.json").read_text(encoding="utf-8")
                )
                trimmed = json.loads(
                    Path("aa_models_trimmed.json").read_text(encoding="utf-8")
                )
            finally:
                os.chdir(original_directory)

        self.assertEqual(raw, [model])
        self.assertEqual(
            trimmed,
            [
                {
                    "name": "Example",
                    "evaluations": {"artificial_analysis_intelligence_index": 0},
                    "pricing": {"free": False},
                    "details": [{"value": "kept"}],
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
