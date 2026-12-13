import importlib.util
from importlib.machinery import SourceFileLoader
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "ogn-location-manager"
LOADER = SourceFileLoader("ogn_manager_discovery", str(SOURCE))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
manager = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(manager)


class TestFlightLGoDiscovery(unittest.TestCase):

    def make_service(self, env_path):
        return {
            "ExecStart": "{ path=/opt/flightLGo/flightLGo }",
            "EnvironmentFiles": (
                f"{{ path={env_path} (ignore_errors=no) }}"
                if env_path else ""
            )
        }

    def write_env(self, directory, name=".env", content=None):
        path = Path(directory) / name
        path.write_text(
            content or
            "ICAO=EdessaGR\nLAT=40.0\nLNG=21.0\nRADIUS=1\n"
        )
        return path

    def test_discovers_valid_flightlgo_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            env = self.write_env(directory)
            services = {"flightlgo.service": self.make_service(env)}

            with patch.object(manager, "systemd_service_details",
                              return_value=services):
                result = manager.discover_flightlgo()

            self.assertEqual(result, ("flightlgo.service", env))

    def test_ignores_unrelated_services(self):
        services = {
            "other.service": {
                "ExecStart": "{ path=/usr/bin/other }",
                "EnvironmentFiles": ""
            }
        }

        with patch.object(manager, "systemd_service_details",
                          return_value=services):
            self.assertIsNone(manager.discover_flightlgo())

    def test_stops_when_environment_file_is_not_identified(self):
        services = {
            "flightlgo.service": self.make_service(None)
        }

        with patch.object(manager, "systemd_service_details",
                          return_value=services):
            with self.assertRaises(SystemExit):
                manager.discover_flightlgo()

    def test_stops_when_environment_file_does_not_exist(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / ".env"
            services = {
                "flightlgo.service": self.make_service(missing)
            }

            with patch.object(manager, "systemd_service_details",
                              return_value=services):
                with self.assertRaises(SystemExit):
                    manager.discover_flightlgo()

    def test_stops_when_required_settings_are_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            env = self.write_env(
                directory,
                content="ICAO=EdessaGR\nLAT=40.0\nLNG=21.0\n"
            )
            services = {
                "flightlgo.service": self.make_service(env)
            }

            with patch.object(manager, "systemd_service_details",
                              return_value=services):
                with self.assertRaises(SystemExit):
                    manager.discover_flightlgo()

    def test_stops_when_multiple_installations_are_found(self):
        with tempfile.TemporaryDirectory() as directory:
            first = self.write_env(directory, ".first.env")
            second = self.write_env(directory, ".second.env")
            services = {
                "flightlgo-one.service": self.make_service(first),
                "flightlgo-two.service": self.make_service(second)
            }

            with patch.object(manager, "systemd_service_details",
                              return_value=services):
                with self.assertRaises(SystemExit):
                    manager.discover_flightlgo()


if __name__ == "__main__":
    unittest.main(verbosity=2)
