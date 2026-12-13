import importlib.util
from importlib.machinery import SourceFileLoader
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "ogn-location-manager"
LOADER = SourceFileLoader("ogn_manager_preflight", str(SOURCE))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
manager = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(manager)


class TestPreflightCheck(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.ogn = root / "Template.conf"
        self.flight = root / ".env"
        self.ogn.write_text("OGN original\n")
        self.flight.write_text("Flight original\n")
        self.ogn_original = self.ogn.read_text()
        self.flight_original = self.flight.read_text()

    def check(self, flight_service="flightlgo.service",
              flight_file=None, original_flight=None,
              flight_active=True, service_states=None):
        if flight_file is None and original_flight is not None:
            flight_file = self.flight
        with patch.object(
            manager,
            "service_state_unchanged",
            side_effect=service_states or [True, True]
        ):
            return manager.preflight_check(
                self.ogn, self.ogn_original, "rtlsdr-ogn.service", True,
                flight_service, flight_file, original_flight, flight_active
            )

    def test_accepts_unchanged_files_and_services(self):
        self.assertIsNone(self.check(
            flight_file=self.flight,
            original_flight=self.flight_original
        ))

    def test_rejects_changed_ogn_configuration(self):
        self.ogn.write_text("changed\n")
        self.assertEqual(
            self.check(flight_file=self.flight,
                       original_flight=self.flight_original),
            "OGN configuration changed during confirmation."
        )

    def test_rejects_changed_flightlgo_configuration(self):
        self.flight.write_text("changed\n")
        self.assertEqual(
            self.check(flight_file=self.flight,
                       original_flight=self.flight_original),
            "FlightLGo configuration changed during confirmation."
        )

    def test_rejects_missing_ogn_configuration(self):
        self.ogn.unlink()
        self.assertEqual(
            self.check(flight_file=self.flight,
                       original_flight=self.flight_original),
            "OGN configuration changed during confirmation."
        )

    def test_rejects_ogn_service_state_change(self):
        self.assertEqual(
            self.check(
                flight_file=self.flight,
                original_flight=self.flight_original,
                service_states=[False]
            ),
            "OGN service state changed during confirmation."
        )

    def test_rejects_flightlgo_service_state_change(self):
        self.assertEqual(
            self.check(
                flight_file=self.flight,
                original_flight=self.flight_original,
                service_states=[True, False]
            ),
            "FlightLGo service state changed during confirmation."
        )

    def test_works_without_flightlgo(self):
        self.assertIsNone(self.check(
            flight_service=None,
            flight_file=None,
            original_flight=None,
            service_states=[True]
        ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
