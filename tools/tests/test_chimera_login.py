"""Olo's login screen on Chimera: when GDM takes over, and the way back.

Run it with `/usr/bin/python3 -m unittest tools/tests/test_chimera_login.py`.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]


class ChimeraLogin(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="olo-cl-")
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)

    def program(self, path, body):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def test_gdm_takes_over_when_olos_screen_cannot_show(self):
        ran, gdm = self.dir / "ran", self.dir / "gdm"
        self.program(gdm, "echo gdm ran")
        # It steps aside at once with 75, and after three quick ends of any other kind.
        for ends, times in ((75, 1), (1, 3)):
            ran.unlink(missing_ok=True)
            self.program(self.dir / "olo-login", f"echo x >> {ran}; exit {ends}")
            done = subprocess.run([REPO / "data/dinit/olo-login-or-gdm", self.dir, gdm], capture_output=True, text=True, timeout=30)
            self.assertEqual(done.stdout.splitlines()[-1], "gdm ran", done.stderr)
            self.assertEqual(len(ran.read_text().split()), times)

    @unittest.skipUnless("ID=chimera" in Path("/etc/os-release").read_text().replace('"', "").split(), "Chimera only")
    def test_there_is_always_one_login_screen(self):
        boot = self.dir / "etc/dinit.d/boot.d"
        boot.mkdir(parents=True)
        (boot / "gdm").symlink_to("/lib/dinit.d/gdm")

        def tool(action, ok=True):
            done = subprocess.run([REPO / "tools/chimera-login", action], env={**os.environ, "OLO_ROOT": str(self.dir)}, capture_output=True, text=True, timeout=30)
            self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
            return [p.name for p in boot.iterdir()]

        # Neither before Olo's is installed nor without GDM to fall back to.
        self.assertEqual(tool("switch", ok=False), ["gdm"])
        (self.dir / "etc/dinit.d/olo-login").touch()
        self.program(self.dir / "usr/local/libexec/olo/olo-login-or-gdm", "")
        self.assertEqual(tool("switch", ok=False), ["gdm"])
        self.program(self.dir / "usr/bin/gdm", "")
        self.assertEqual(tool("switch"), ["olo-login"])
        self.assertEqual(tool("uninstall", ok=False), ["olo-login"])
        self.assertEqual(tool("revert"), ["gdm"])
        self.assertEqual(tool("uninstall"), ["gdm"])


if __name__ == "__main__":
    unittest.main()
