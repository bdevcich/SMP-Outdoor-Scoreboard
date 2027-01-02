"""The Mac desktop icon installer, with stand-ins for the Mac-only tools."""
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from support import REPO

INSTALLER = "Install Desktop Icon.command"
STUB_PROGRAM = """import os
with open("ran.txt", "a") as f:
    f.write(os.getcwd() + "\\n")
"""


@unittest.skipIf(os.name == "nt", "the installer is for the Mac")
class InstallerTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.temp = os.path.realpath(folder.name)
        self.home = os.path.join(self.temp, "home")
        self.bin = os.path.join(self.temp, "bin")
        os.makedirs(os.path.join(self.home, "Desktop"))
        os.makedirs(self.bin)
        os.makedirs(os.path.join(self.temp, "tmp"))
        self.app = os.path.join(self.home, "Desktop", "SMP Scoreboard.app")
        self.log = os.path.join(self.home, "Library", "Logs", "SMP Scoreboard.log")
        self.pid_file = os.path.join(self.temp, "tmp", "smp-scoreboard.pid")
        self.popup_file = os.path.join(self.temp, "popups.txt")

        self.make_tool("osascript", 'printf "%s\\n" "$@" >> "$POPUPS"')
        self.make_tool("sips", 'for last; do :; done; : > "$last"')
        self.make_tool("iconutil", 'while [ "$1" != "-o" ]; do shift; done; : > "$2"')
        self.make_tool("python3", 'exec "%s" "$@"' % sys.executable)
        self.make_repo(self.temp)
        self.env = dict(
            os.environ, HOME=self.home, TMPDIR=os.path.join(self.temp, "tmp"),
            PATH=self.bin + os.pathsep + os.environ["PATH"], POPUPS=self.popup_file,
            SCOREBOARD_PYTHON=os.path.join(self.bin, "python3"))

    def make_tool(self, name, script):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write("#!/bin/bash\n" + script + "\n")
        os.chmod(path, 0o755)

    def make_repo(self, parent):
        self.repo = os.path.join(parent, "Rink's Score Board")
        os.makedirs(self.repo)
        for name in (INSTALLER, "scoreboard_icon.png"):
            if os.path.exists(os.path.join(REPO, name)):
                shutil.copy(os.path.join(REPO, name), self.repo)
        self.set_program(STUB_PROGRAM)

    def set_program(self, source):
        with open(os.path.join(self.repo, "SMPScoreboardUI.py"), "w") as f:
            f.write(source)

    def run_script(self, path, **env):
        return subprocess.run(
            ["/bin/bash", path], cwd="/", env=dict(self.env, **env), timeout=30,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)

    def install(self, **env):
        return self.run_script(os.path.join(self.repo, INSTALLER), **env)

    def installed(self, **env):
        result = self.install(**env)
        self.assertEqual(result.returncode, 0, result.stdout)
        return result.stdout

    @property
    def start_script(self):
        return os.path.join(self.app, "Contents", "MacOS", "scoreboard")

    def click(self):
        return self.run_script(self.start_script)

    def read(self, path):
        if not os.path.exists(path):
            return ""
        with open(path) as f:
            return f.read()

    def popups(self):
        return self.read(self.popup_file)

    def runs(self):
        return self.read(os.path.join(self.repo, "ran.txt")).splitlines()

    # Starting

    def test_icon_starts_program_from_repo_folder(self):
        self.installed()
        result = self.click()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.runs(), [self.repo])
        self.assertEqual(self.popups(), "")

    def test_second_click_does_not_open_second_copy(self):
        self.set_program(STUB_PROGRAM + "import time\ntime.sleep(20)\n")
        self.installed()
        first = subprocess.Popen(["/bin/bash", self.start_script], env=self.env, cwd="/")
        self.addCleanup(first.wait)
        self.addCleanup(lambda: os.kill(int(self.read(self.pid_file)), 15))
        deadline = time.time() + 10
        while not self.runs() and time.time() < deadline:
            time.sleep(0.05)
        second = self.click()
        self.assertEqual(second.returncode, 0)
        self.assertIn("The scoreboard is already open.", self.popups())
        self.assertEqual(len(self.runs()), 1)

    def test_stale_marker_is_ignored(self):
        self.installed()
        with open(self.pid_file, "w") as f:
            f.write(str(os.getpid()))
        self.assertEqual(self.click().returncode, 0)
        self.assertEqual(len(self.runs()), 1)

    # Problems starting

    def test_moved_folder(self):
        self.installed()
        os.rename(self.repo, self.repo + " moved")
        self.assertNotEqual(self.click().returncode, 0)
        self.assertIn("has moved or been deleted", self.popups())

    def test_python_removed(self):
        self.installed()
        os.remove(os.path.join(self.bin, "python3"))
        self.assertNotEqual(self.click().returncode, 0)
        self.assertIn("Python could not be started", self.popups())

    def test_program_failure_points_to_log(self):
        self.set_program('raise RuntimeError("boom")\n')
        self.installed()
        self.assertNotEqual(self.click().returncode, 0)
        self.assertIn(self.log, self.popups())
        self.assertIn("boom", self.read(self.log))

    # Installing

    def test_app_is_complete(self):
        self.installed()
        contents = os.path.join(self.app, "Contents")
        with open(os.path.join(contents, "Info.plist"), "rb") as f:
            plist = plistlib.load(f)
        self.assertEqual(plist, {
            "CFBundleExecutable": "scoreboard",
            "CFBundleIdentifier": "local.smp.scoreboard",
            "CFBundleName": "SMP Scoreboard",
            "CFBundleIconFile": "scoreboard",
            "CFBundlePackageType": "APPL",
            "LSUIElement": True,
        })
        self.assertTrue(os.access(self.start_script, os.X_OK))
        self.assertTrue(os.path.isfile(os.path.join(contents, "Resources", "scoreboard.icns")))

    def test_reinstall_replaces_app(self):
        self.installed()
        stray = os.path.join(self.app, "stray.txt")
        open(stray, "w").close()
        self.installed()
        self.assertFalse(os.path.exists(stray))
        self.assertEqual(self.click().returncode, 0)

    def test_icon_failure_still_installs(self):
        self.make_tool("iconutil", "exit 1")
        self.assertIn("plain icon", self.installed())
        self.assertEqual(self.click().returncode, 0)

    def test_old_tk_is_refused(self):
        old = os.path.join(self.temp, "old")
        os.makedirs(old)
        with open(os.path.join(old, "tkinter.py"), "w") as f:
            f.write("TkVersion = 8.5\n")
        result = self.install(PYTHONPATH=old)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("README.md", result.stdout)
        self.assertFalse(os.path.exists(self.app))

    def test_warns_when_repo_is_in_documents(self):
        self.assertNotIn("may block", self.installed())
        self.make_repo(os.path.join(self.home, "Documents"))
        self.assertIn("may block", self.installed())


if __name__ == "__main__":
    unittest.main()
