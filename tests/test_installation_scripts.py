import os
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
INSTALLER = PROJECT / "scripts" / "install.sh"
UNINSTALLER = PROJECT / "scripts" / "uninstall.sh"


class TestInstallationScripts(unittest.TestCase):

    def test_shell_syntax(self):
        for script in (INSTALLER, UNINSTALLER):
            result = subprocess.run(
                ["bash", "-n", str(script)],
                capture_output=True,
                text=True
            )
            self.assertEqual(
                result.returncode, 0,
                msg=result.stderr
            )

    def test_installation_in_temporary_root(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["DESTDIR"] = directory
            env["PREFIX"] = "/usr/local"

            result = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )

            self.assertEqual(
                result.returncode, 0,
                msg=result.stdout + result.stderr
            )

            executable = (
                Path(directory) /
                "usr/local/bin/ogn-location-manager"
            )
            uninstaller = (
                Path(directory) /
                "usr/local/lib/ogn-location-manager/uninstall.sh"
            )

            self.assertTrue(executable.is_file())
            self.assertTrue(os.access(executable, os.X_OK))
            self.assertTrue(uninstaller.is_file())
            self.assertTrue(os.access(uninstaller, os.X_OK))

            self.assertEqual(
                executable.read_bytes(),
                (PROJECT / "ogn-location-manager").read_bytes()
            )

    def test_uninstaller_removes_only_application_files(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["DESTDIR"] = directory
            env["PREFIX"] = "/usr/local"

            install = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )
            self.assertEqual(
                install.returncode, 0,
                msg=install.stdout + install.stderr
            )

            root = Path(directory)
            executable = root / "usr/local/bin/ogn-location-manager"
            lib_dir = root / "usr/local/lib/ogn-location-manager"
            uninstaller = lib_dir / "uninstall.sh"

            unrelated = lib_dir / "unrelated.txt"
            unrelated.write_text("Keep this file.")

            config_dir = root / "etc/rtlsdr-ogn"
            config_dir.mkdir(parents=True)
            config = config_dir / "Template.conf"
            config.write_text("Original OGN configuration.")

            result = subprocess.run(
                ["bash", str(uninstaller)],
                env=env,
                capture_output=True,
                text=True
            )

            self.assertEqual(
                result.returncode, 0,
                msg=result.stdout + result.stderr
            )

            self.assertFalse(executable.exists())
            self.assertFalse(uninstaller.exists())
            self.assertTrue(unrelated.exists())
            self.assertEqual(
                config.read_text(),
                "Original OGN configuration."
            )

    def test_scripts_do_not_manage_system_services(self):
        for script in (INSTALLER, UNINSTALLER):
            content = script.read_text()
            self.assertNotIn("systemctl", content)
            self.assertNotIn("service ", content)

    def test_scripts_do_not_reference_receiver_configuration(self):
        for script in (INSTALLER, UNINSTALLER):
            content = script.read_text()
            self.assertNotIn("Template.conf", content)
            self.assertNotIn("/etc/rtlsdr-ogn", content)


    def test_reinstallation_replaces_previous_version(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["DESTDIR"] = directory
            env["PREFIX"] = "/usr/local"

            first = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )
            self.assertEqual(first.returncode, 0, msg=first.stderr)

            root = Path(directory)
            executable = root / "usr/local/bin/ogn-location-manager"
            executable.write_text("OLD VERSION")

            second = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )
            self.assertEqual(second.returncode, 0, msg=second.stderr)

            self.assertEqual(
                executable.read_bytes(),
                (PROJECT / "ogn-location-manager").read_bytes()
            )


    def test_failed_installation_restores_previous_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bin_dir = root / "usr/local/bin"
            lib_dir = root / "usr/local/lib/ogn-location-manager"
            fake_bin = root / "fake-bin"

            bin_dir.mkdir(parents=True)
            lib_dir.mkdir(parents=True)
            fake_bin.mkdir()

            executable = bin_dir / "ogn-location-manager"
            uninstaller = lib_dir / "uninstall.sh"

            executable.write_text("OLD EXECUTABLE")
            uninstaller.write_text("OLD UNINSTALLER")

            real_mv = subprocess.run(
                ["bash", "-c", "command -v mv"],
                capture_output=True,
                text=True,
                check=True
            ).stdout.strip()

            wrapper = fake_bin / "mv"
            wrapper.write_text(
                "#!/bin/bash\n"
                "count=0\n"
                'if [[ -f "$MV_COUNT_FILE" ]]; then '
                'read -r count < "$MV_COUNT_FILE"; fi\n'
                "count=$((count + 1))\n"
                'printf "%s\\n" "$count" > "$MV_COUNT_FILE"\n'
                'if [[ "$count" -eq 2 ]]; then exit 73; fi\n'
                'exec "$REAL_MV" "$@"\n'
            )
            wrapper.chmod(0o755)

            env = os.environ.copy()
            env["DESTDIR"] = str(root)
            env["PREFIX"] = "/usr/local"
            env["REAL_MV"] = real_mv
            env["MV_COUNT_FILE"] = str(root / "mv-count")
            env["PATH"] = str(fake_bin) + os.pathsep + env["PATH"]

            result = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(executable.read_text(), "OLD EXECUTABLE")
            self.assertEqual(uninstaller.read_text(), "OLD UNINSTALLER")


    def test_uninstaller_preserves_backups_and_flightlgo(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["DESTDIR"] = directory
            env["PREFIX"] = "/usr/local"

            install = subprocess.run(
                ["bash", str(INSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )
            self.assertEqual(install.returncode, 0, msg=install.stderr)

            root = Path(directory)

            backup_dir = root / "etc/rtlsdr-ogn"
            backup_dir.mkdir(parents=True)
            backup = backup_dir / "Template.conf.backup"
            backup.write_text("Original OGN backup")

            flightlgo_dir = root / "home/pi/flightLGo"
            flightlgo_dir.mkdir(parents=True)
            flightlgo_config = flightlgo_dir / ".env"
            flightlgo_config.write_text("LAT=40.84\nLNG=21.82\n")
            flightlgo_backup = flightlgo_dir / ".env.backup"
            flightlgo_backup.write_text("Previous FlightLGo settings")

            uninstaller = (
                root / "usr/local/lib/ogn-location-manager/uninstall.sh"
            )

            result = subprocess.run(
                ["bash", str(uninstaller)],
                env=env,
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertEqual(backup.read_text(), "Original OGN backup")
            self.assertEqual(
                flightlgo_config.read_text(),
                "LAT=40.84\nLNG=21.82\n"
            )
            self.assertEqual(
                flightlgo_backup.read_text(),
                "Previous FlightLGo settings"
            )

    def test_uninstaller_when_not_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["DESTDIR"] = directory
            env["PREFIX"] = "/usr/local"

            result = subprocess.run(
                ["bash", str(UNINSTALLER)],
                env=env,
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertIn(
                "does not appear to be installed",
                result.stdout
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
