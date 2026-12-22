"""Check the parallel test runner against a stand-in for Godot."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

RUNNER = Path(__file__).with_name("run.py")
# The runner calls: godot --headless --path ROOT -s tests/NAME.gd
GODOT = """#!/bin/sh
case "$5" in
  tests/code.gd) exit 3 ;;
  tests/error.gd) echo "SCRIPT ERROR: broken" ;;
  tests/hang.gd) echo $$ > hang.pid; exec sleep 60 ;;
  tests/killed.gd) echo x >> killed; [ $(wc -l < killed) = 2 ] || kill -9 $$ ;;
  tests/doomed.gd) kill -9 $$ ;;
  tests/data.gd) [ -z "$(ls -A "$XDG_DATA_HOME")" ] || exit 1 ;;
esac
"""


class Runner(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        (self.project / "tests").mkdir()
        (self.project / "scratch").mkdir()
        shutil.copy(RUNNER, self.project / "tests")
        for name in ("code", "data", "doomed", "error", "flyby", "hang", "killed", "performance"):
            (self.project / "tests" / f"{name}.gd").touch()
        godot = self.project / "godot"
        godot.write_text(GODOT)
        godot.chmod(0o755)
        self.environment = {**os.environ, "TMPDIR": str(self.project / "scratch")}

    def command(self, *args):
        return [sys.executable, str(self.project / "tests/run.py"), "--capped", "--godot", "./godot", *args]

    def run_tests(self, *args):
        return subprocess.run(self.command(*args), cwd=self.project, env=self.environment,
                              capture_output=True, text=True, timeout=30)

    def scratch(self):
        return list((self.project / "scratch").iterdir())

    def test_pass(self):
        result = self.run_tests("tests/data.gd")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 of 1 tests passed", result.stdout)
        history = json.loads((self.project / ".godot/test_history.json").read_text())
        self.assertEqual(list(history), ["data"])
        self.assertLess(history["data"]["gb"], 1)
        self.assertEqual(self.scratch(), [])

    def test_every_failure_is_reported(self):
        result = self.run_tests("--timeout", "1")
        self.assertEqual(result.returncode, 1, result.stderr)
        # The benchmarks are left out of the full run.
        self.assertIn("2 of 6 tests passed", result.stdout)
        for problem in ("code: exit code 3", "error: printed SCRIPT ERROR: broken",
                        "hang: timed out after 1 s", "doomed: exit code -9"):
            self.assertIn(problem, result.stdout)
        # A failed test keeps its log.
        folder, = self.scratch()
        self.assertIn("broken", (folder / "error.log").read_text())

    def test_killed_test_runs_again(self):
        result = self.run_tests("killed")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("run again alone", result.stdout)

    def test_unknown_names(self):
        for name in ("flyby", "missing"):
            result = self.run_tests(name)
            self.assertEqual(result.returncode, 1)
            self.assertIn(name, result.stderr)

    def test_godot_path_is_relative_to_the_caller(self):
        elsewhere = self.project / "elsewhere"
        elsewhere.mkdir()
        shutil.copy(self.project / "godot", elsewhere / "engine")
        result = subprocess.run(self.command("data", "--godot", "./engine"), cwd=elsewhere,
                                env=self.environment, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_stopping_the_runner_stops_its_tests(self):
        for sent in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=sent.name):
                note = self.project / "hang.pid"
                note.unlink(missing_ok=True)
                runner = subprocess.Popen(self.command("hang"), cwd=self.project, env=self.environment,
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.addCleanup(runner.kill)
                deadline = time.monotonic() + 10
                while not (note.exists() and note.read_text().strip()) and time.monotonic() < deadline:
                    time.sleep(.02)
                child = int(note.read_text())
                runner.send_signal(sent)
                code = runner.wait(10)
                alive = Path(f"/proc/{child}").exists()
                if alive:
                    os.kill(child, signal.SIGKILL)
                self.assertFalse(alive, "the test outlived the runner")
                self.assertEqual(code, 130)
                self.assertEqual(self.scratch(), [])


if __name__ == "__main__":
    unittest.main()
