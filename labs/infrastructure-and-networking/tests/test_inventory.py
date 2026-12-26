import datetime
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect import validate_snapshot
from inventory import probe


class ProbeTests(unittest.TestCase):
    @patch("inventory.subprocess.run")
    def test_json(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, '[{"x": 1}]', "")
        result = probe("ip", "-j", "address", parse_json=True)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["data"], [{"x": 1}])

    @patch("inventory.subprocess.run")
    def test_permission_failure(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, "", "denied")
        self.assertEqual(probe("nft", "list", "ruleset")["status"], "failed")

    @patch("inventory.subprocess.run", side_effect=FileNotFoundError)
    def test_missing_command(self, _):
        self.assertEqual(probe("missing")["status"], "unavailable")

    @patch("inventory.subprocess.run")
    def test_invalid_json(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, "oops", "")
        self.assertEqual(probe("ip", parse_json=True)["status"], "invalid_json")

    @patch("inventory.subprocess.run",
           side_effect=subprocess.TimeoutExpired("command", 8))
    def test_timeout(self, _):
        self.assertEqual(probe("slow")["status"], "unavailable")


class SnapshotTests(unittest.TestCase):
    def test_valid_and_wrong_system(self):
        snapshot = {
            "schema_version": 1,
            "captured_at_utc": datetime.datetime.now(
                datetime.timezone.utc).isoformat(),
            "identity": {"system": "Linux", "hostname": "example"},
            **{section: {} for section in
               ("hardware", "network", "security", "services", "power")},
        }
        self.assertIs(validate_snapshot(snapshot), snapshot)
        snapshot["identity"]["system"] = "Windows"
        with self.assertRaises(ValueError):
            validate_snapshot(snapshot)

    def test_wrong_schema(self):
        with self.assertRaises(ValueError):
            validate_snapshot({"schema_version": 99})


if __name__ == "__main__":
    unittest.main()
