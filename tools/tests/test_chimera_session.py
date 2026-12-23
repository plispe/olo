"""tools/chimera-session in a staging folder, with made-up system tools.

Run it with `/usr/bin/python3 -m unittest tools/tests/test_chimera_session.py`.
"""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "chimera-session"
NEEDED = ["olo-session", "olo-app-server", "olo-wlproxy", "olo-deskbar", "olo-tracker"]


class ChimeraSession(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="olo-cs-")
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        self.root, self.build, self.home, self.bin = (self.dir / n for n in ("root", "build", "home", "bin"))
        for d in (self.build, self.home, self.bin, self.dir / "run", self.root / "dev/dri", self.root / "etc/gdm"):
            d.mkdir(parents=True)
        self.sessions = self.root / "usr/share/wayland-sessions"
        self.sessions.mkdir(parents=True)
        (self.sessions / "gnome.desktop").write_text("[Desktop Entry]\nExec=/usr/bin/gnome-session\n")
        (self.root / "etc/gdm/custom.conf").write_text("[daemon]\n")
        (self.root / "dev/dri/card0").touch()
        for name in NEEDED:
            self.program(self.build / name, "")
        self.program(self.bin / "ldd", "")
        self.program(self.bin / "loginctl", "echo Id=seat0; echo CanGraphical=yes")
        self.program(self.bin / "apk", "echo libseat-0.9.3-r0")
        # Reaching for root would be a bug in a staging folder.
        self.program(self.bin / "doas", f"touch {self.dir}/doas-ran; exit 1")
        bus = socket.socket(socket.AF_UNIX)
        self.addCleanup(bus.close)
        bus.bind(str(self.dir / "run/bus"))
        bus.listen()

    def program(self, path, body):
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def run_tool(self, *args, ok=True):
        env = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin", "XDG_RUNTIME_DIR": str(self.dir / "run")}
        done = subprocess.run([sys.executable, str(TOOL), *args, "--root", str(self.root), "--from", str(self.build)],
                              env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        self.assertFalse((self.dir / "doas-ran").exists())
        return done.stdout + done.stderr

    def tree(self):
        return {str(p.relative_to(self.root)): p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

    def test_install_twice_and_uninstall_leave_the_rest_alone(self):
        before = self.tree()
        self.run_tool("install", "--dry-run")
        self.assertEqual(self.tree(), before)
        self.run_tool("install")
        first = self.tree()
        self.run_tool("install")
        self.assertEqual(self.tree(), first)
        entry = (self.sessions / "olo.desktop").read_text()
        self.assertIn(f"\nExec={self.home}/.local/opt/olo/bin/olo-session\n", entry)
        self.assertNotIn("TryExec", entry)
        self.assertEqual({k: first[k] for k in before}, before)
        self.run_tool("check")
        self.run_tool("uninstall", "--dry-run")
        self.assertEqual(self.tree(), first)
        self.run_tool("uninstall")
        self.assertEqual({k: v for k, v in self.tree().items() if v is not None}, {k: v for k, v in before.items() if v is not None})
        self.run_tool("uninstall")

    def test_nothing_is_written_without_a_program_or_a_library(self):
        before = self.tree()
        self.program(self.bin / "ldd", "echo 'Error loading shared library libseat.so.1: No such file (needed by x)' >&2; exit 1")
        self.assertIn("doas apk add libseat)", self.run_tool("install", ok=False))
        self.program(self.bin / "ldd", "")
        (self.build / "olo-wlproxy").unlink()
        self.assertIn("olo-wlproxy", self.run_tool("install", ok=False))
        self.assertEqual(self.tree(), before)

    def test_another_ones_entry_or_folder_is_kept(self):
        (self.sessions / "olo.desktop").write_text("[Desktop Entry]\nExec=/opt/other\n")
        before = self.tree()
        for action in ("install", "uninstall"):
            self.run_tool(action, ok=False)
        (self.sessions / "olo.desktop").unlink()
        mine = self.root / str(self.home / ".local/opt/olo").lstrip("/")
        mine.mkdir(parents=True)
        (mine / "notes").write_text("mine")
        for action in ("install", "uninstall"):
            self.run_tool(action, ok=False)
        self.assertEqual((mine / "notes").read_text(), "mine")
        self.assertIn("usr/share/wayland-sessions/gnome.desktop", before)

    def test_check_names_each_missing_part(self):
        self.run_tool("install")
        self.assertIn("Ready", self.run_tool("check"))
        faults = [
            (lambda: self.program(self.bin / "loginctl", "exit 1"), ["elogind", "graphics on seat0"]),
            (lambda: (self.root / "dev/dri/card0").unlink(), ["no /dev/dri/card*"]),
            (lambda: (self.root / "etc/gdm/custom.conf").write_text("[daemon]\nWaylandEnable=false\n"), ["WaylandEnable=false"]),
            (lambda: (self.dir / "run/bus").unlink(), ["user bus"]),
            (lambda: (self.sessions / "olo.desktop").unlink(), ["session entry"]),
        ]
        for fault, said in faults:
            fault()
            missing = [line for line in self.run_tool("check", ok=False).splitlines() if line.startswith("MISSING")]
            for words in said:
                self.assertTrue(any(words in line for line in missing), (words, missing))


if __name__ == "__main__":
    unittest.main()
