import json
import tempfile
import unittest
from pathlib import Path

from factory.core.config import load_config
from factory.core.models import FactoryId


class FactoryConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / "factory.json"
        self.path.write_text(json.dumps({
            "factory_id": "max",
            "max_repair_attempts": 2,
        }), encoding="utf-8")

    def test_loads_repository_baseline(self):
        config = load_config(Path("config/factory.json"), {})
        self.assertEqual(config.factory_id, FactoryId("max-autonomous-software-factory"))
        self.assertEqual(config.max_repair_attempts, 0)

    def test_environment_overrides_file(self):
        config = load_config(self.path, {
            "FACTORY_ID": "  example  ",
            "FACTORY_MAX_REPAIR_ATTEMPTS": "3",
        })
        self.assertEqual(config.factory_id, FactoryId("example"))
        self.assertEqual(config.max_repair_attempts, 3)

    def test_rejects_invalid_values(self):
        for bad in (-1, True, 1.5, "2", None):
            with self.subTest(value=bad):
                self.path.write_text(json.dumps({"factory_id": "max", "max_repair_attempts": bad}))
                with self.assertRaises(ValueError):
                    load_config(self.path, {})

    def test_rejects_missing_extra_and_invalid_fields(self):
        for data in ({}, {"factory_id": "", "max_repair_attempts": 0},
                     {"factory_id": "max", "max_repair_attempts": 0, "extra": 1}, []):
            with self.subTest(data=data):
                self.path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    load_config(self.path, {})

    def test_rejects_bad_environment(self):
        for raw in ("", "-1", "1.5", " 2", "²", "9" * 5000):
            with self.subTest(raw=raw[:10]):
                with self.assertRaises(ValueError):
                    load_config(self.path, {"FACTORY_MAX_REPAIR_ATTEMPTS": raw})
        with self.assertRaises(ValueError):
            load_config(self.path, {"FACTORY_ID": "  "})

    def test_rejects_missing_or_malformed_file(self):
        with self.assertRaises(ValueError):
            load_config(self.path.parent / "missing", {})
        self.path.write_text("{")
        with self.assertRaises(ValueError):
            load_config(self.path, {})


if __name__ == "__main__":
    unittest.main()
