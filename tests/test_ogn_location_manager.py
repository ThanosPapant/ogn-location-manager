import importlib.util
from importlib.machinery import SourceFileLoader
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "ogn-location-manager"
LOADER = SourceFileLoader("ogn_manager", str(SOURCE))
SPEC = importlib.util.spec_from_loader("ogn_manager", LOADER)
manager = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(manager)


class TestConfigurationParsing(unittest.TestCase):

    def test_extract_position_block(self):
        text = 'Position: { Latitude = +40.5; Longitude = +21.8; };'
        block = manager.extract_block(text, "Position")
        self.assertIn("Latitude", block)
        self.assertIn("Longitude", block)

    def test_extract_nested_block(self):
        text = 'Position: { Nested: { Value = 10; }; Altitude = 635; };'
        block = manager.extract_block(text, "Position")
        self.assertIn("Altitude", block)
        self.assertIn("Nested", block)

    def test_read_numeric_value(self):
        self.assertEqual(
            manager.read_value("Latitude = +40.841843;", "Latitude"),
            "+40.841843"
        )

    def test_read_quoted_value(self):
        self.assertEqual(
            manager.read_value('Call = "EdessaGR";', "Call"),
            "EdessaGR"
        )

    def test_update_value(self):
        original = 'Position: { Latitude = +40.0; Longitude = +21.0; };'
        updated = manager.update_value(
            original, "Position", "Latitude", "+41.0"
        )
        self.assertIn("Latitude = +41.0;", updated)
        self.assertIn("Longitude = +21.0;", updated)

    def test_missing_block_fails_safely(self):
        with self.assertRaises(SystemExit):
            manager.extract_block("APRS: { Call = X; };", "Position")


class TestFlightLGoConfiguration(unittest.TestCase):

    def test_update_preserves_radius(self):
        original = (
            "ICAO=EdessaGR\n"
            "LAT=40.0\n"
            "LNG=21.0\n"
            "RADIUS=1\n"
        )
        updated = manager.update_env(original, {
            "ICAO": "NewAirport",
            "LAT": "41.123456",
            "LNG": "22.123456"
        })
        values = manager.read_env_from_text(updated)
        self.assertEqual(values["ICAO"], "NewAirport")
        self.assertEqual(values["LAT"], "41.123456")
        self.assertEqual(values["LNG"], "22.123456")
        self.assertEqual(values["RADIUS"], "1")

    def test_update_preserves_unrelated_variables(self):
        original = "ICAO=Old\nRADIUS=5\nOTHER=value\n"
        updated = manager.update_env(original, {"ICAO": "New"})
        self.assertIn("RADIUS=5", updated)
        self.assertIn("OTHER=value", updated)

    def test_add_missing_variables(self):
        original = "ICAO=Old\nRADIUS=2\n"
        updated = manager.update_env(original, {
            "ICAO": "New",
            "LAT": "40.5",
            "LNG": "21.5"
        })
        values = manager.read_env_from_text(updated)
        self.assertEqual(values["LAT"], "40.5")
        self.assertEqual(values["LNG"], "21.5")

    def test_preserve_crlf_newlines(self):
        original = "ICAO=Old\r\nLAT=40\r\nRADIUS=1\r\n"
        updated = manager.update_env(original, {"ICAO": "New"})
        self.assertIn("\r\n", updated)
        self.assertNotIn("\n", updated.replace("\r\n", ""))

    def test_preserve_missing_final_newline(self):
        original = "ICAO=Old"
        updated = manager.update_env(original, {"ICAO": "New"})
        self.assertEqual(updated, "ICAO=New")


class TestFileProtection(unittest.TestCase):

    def test_backup_can_restore_original_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "receiver.conf"
            target.write_text("Original configuration\\n")
            backup = manager.backup_file(target)

            manager.write_file(target, "Modified configuration\\n")
            self.assertEqual(target.read_text(), "Modified configuration\\n")

            manager.write_file(target, backup.read_text())
            self.assertEqual(target.read_text(), "Original configuration\\n")

    def test_backup_is_identical(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "receiver.conf"
            source.write_bytes(b"Original configuration\n")
            backup = manager.backup_file(source)
            self.assertTrue(backup.exists())
            self.assertEqual(source.read_bytes(), backup.read_bytes())

    def test_atomic_write_changes_content(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "receiver.conf"
            target.write_text("Old configuration\n")
            manager.write_file(target, "New configuration\n")
            self.assertEqual(
                target.read_text(), "New configuration\n"
            )

    def test_atomic_write_preserves_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "receiver.conf"
            target.write_text("Original\n")
            target.chmod(0o640)
            manager.write_file(target, "Updated\n")
            self.assertEqual(
                os.stat(target).st_mode & 0o777, 0o640
            )


class TestServiceState(unittest.TestCase):

    def test_unchanged_active_service(self):
        with patch.object(manager, "service_active", return_value=True):
            self.assertTrue(manager.service_state_unchanged("test.service", True))

    def test_changed_service_state(self):
        with patch.object(manager, "service_active", return_value=False):
            self.assertFalse(manager.service_state_unchanged("test.service", True))


class TestInputValidation(unittest.TestCase):

    def test_number_rejects_invalid_then_accepts_valid(self):
        with patch("builtins.input", side_effect=["invalid", "41.5"]):
            result = manager.ask_number("Latitude", "40", -90, 90)
        self.assertEqual(result, "41.5")

    def test_text_rejects_invalid_then_accepts_valid(self):
        with patch("builtins.input", side_effect=["bad value", "NewStation"]):
            result = manager.ask_text(
                "Callsign", "OldStation", r"[A-Za-z0-9_-]+", 16
            )
        self.assertEqual(result, "NewStation")


def _read_env_from_text(text):
    values = {}
    import re
    for line in text.splitlines():
        match = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
        if match:
            values[match.group(1)] = (
                match.group(2).strip().strip('"').strip("'")
            )
    return values


manager.read_env_from_text = _read_env_from_text


if __name__ == "__main__":
    unittest.main(verbosity=2)
