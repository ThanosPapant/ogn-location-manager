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


if __name__ == "__main__":
    unittest.main(verbosity=2)
