#!/usr/bin/env python3
"""Run the headless tests in parallel without exceeding a memory budget.

    python3 tests/run.py                 every headless test
    python3 tests/run.py viper city_haze only the named tests
    python3 tests/run.py --memory 12     a larger budget, in GB

Each test gets its own process and empty data folder. A test passes when it
exits with 0 and prints no engine error. Its duration and peak memory are
remembered in .godot/ so the next run can start the slowest tests first and
fit as many as the budget allows.
"""

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / ".godot" / "test_history.json"
# These benchmarks need a GPU display.
BENCHMARKS = {"flyby", "performance"}
# Assumed for a test that has not been measured yet.
UNKNOWN_SECONDS = 30.0
UNKNOWN_GB = 1.5
# Peaks vary a little between runs.
MARGIN = 1.1
KILLED = -signal.SIGKILL


def parse() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the headless tests in parallel.")
    parser.add_argument("names", nargs="*", help="tests to run, such as viper or tests/viper.gd")
    parser.add_argument("--memory", type=float, default=7.0, help="memory budget in GB (default 7)")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2),
                        help="most tests at once (default half the processors)")
    parser.add_argument("--timeout", type=float, default=900.0, help="seconds allowed per test")
    parser.add_argument("--godot", default=os.environ.get("GODOT", "godot"), help="Godot executable")
    parser.add_argument("--capped", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.memory <= 0 or options.jobs < 1 or options.timeout <= 0:
        parser.error("--memory, --jobs and --timeout must be positive")
    if not sys.platform.startswith("linux"):
        parser.error("this runner needs Linux to isolate player data and measure memory")
    found = shutil.which(options.godot)
    if not found:
        parser.error(f"cannot find the Godot executable '{options.godot}'")
    # Tests run from the project folder, wherever the runner was started.
    options.godot = os.path.abspath(found)
    return options


def cap(options: argparse.Namespace) -> None:
    """Restart inside a systemd scope, so the kernel enforces the budget too."""
    if options.capped:
        return
    scope = ["systemd-run", "--user", "--scope", "--quiet", "-p", f"MemoryMax={int(options.memory * 1024)}M",
             "-p", "MemorySwapMax=0", "-p", "OOMPolicy=continue"]
    if shutil.which(scope[0]) and subprocess.run([*scope, "true"], capture_output=True).returncode == 0:
        os.execvp(scope[0], [*scope, sys.executable, str(Path(__file__).resolve()), "--capped", *sys.argv[1:]])
    print("systemd cannot enforce the memory budget here; it rests on estimates alone.", flush=True)


def choose(names: list[str]) -> list[str]:
    known = {path.stem for path in (ROOT / "tests").glob("*.gd")}
    if not names:
        return sorted(known - BENCHMARKS)
    wanted = list(dict.fromkeys(Path(name).stem for name in names))
    for name in wanted:
        if name in BENCHMARKS:
            sys.exit(f"{name} is a benchmark and needs a GPU display.")
        if name not in known:
            sys.exit(f"There is no tests/{name}.gd.")
    return wanted


def recall() -> dict[str, dict[str, float]]:
    try:
        history = json.loads(HISTORY.read_text())
        return {name: {"seconds": float(entry["seconds"]), "gb": float(entry["gb"])}
                for name, entry in history.items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def remember(history: dict[str, dict[str, float]]) -> None:
    HISTORY.parent.mkdir(exist_ok=True)
    draft = HISTORY.with_suffix(".tmp")
    draft.write_text(json.dumps(history, indent=1, sort_keys=True))
    draft.replace(HISTORY)


class Suite:
    def __init__(self, options: argparse.Namespace, names: list[str], scratch: Path) -> None:
        self.options = options
        self.scratch = scratch
        self.history = recall()
        self.waiting = sorted(names, key=lambda name: -self.expected(name)["seconds"])
        self.total = len(names)
        self.running: dict[int, dict] = {}
        self.alone: set[str] = set()
        self.passed: list[str] = []
        self.failed: dict[str, str] = {}

    def expected(self, name: str) -> dict[str, float]:
        return self.history.get(name, {"seconds": UNKNOWN_SECONDS, "gb": UNKNOWN_GB})

    def fits(self, name: str) -> bool:
        if not self.running:
            return True
        if name in self.alone or any(job["name"] in self.alone for job in self.running.values()):
            return False
        used = sum(self.expected(job["name"])["gb"] for job in self.running.values())
        return (used + self.expected(name)["gb"]) * MARGIN <= self.options.memory

    def fill(self) -> None:
        for name in list(self.waiting):
            if len(self.running) >= self.options.jobs:
                return
            if self.fits(name):
                self.waiting.remove(name)
                self.start(name)

    def start(self, name: str) -> None:
        data = self.scratch / "data" / name
        shutil.rmtree(data, ignore_errors=True)
        data.mkdir(parents=True)
        log = self.scratch / f"{name}.log"
        with log.open("wb") as output:
            process = subprocess.Popen(
                [self.options.godot, "--headless", "--path", str(ROOT), "-s", f"tests/{name}.gd"],
                cwd=ROOT, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                env={**os.environ, "XDG_DATA_HOME": str(data)}, start_new_session=True)
        self.running[process.pid] = {"name": name, "log": log, "data": data, "process": process,
                                     "began": time.monotonic(), "late": False}

    def reap(self) -> bool:
        """Collect one finished test, if any."""
        for pid, job in self.running.items():
            done, status, usage = os.wait4(pid, os.WNOHANG)
            if done:
                del self.running[pid]
                job["process"].returncode = os.waitstatus_to_exitcode(status)
                stop(pid)
                self.judge(job, usage.ru_maxrss / 1024 ** 2)
                return True
            if time.monotonic() - job["began"] > self.options.timeout and not job["late"]:
                job["late"] = True
                stop(pid)
        return False

    def judge(self, job: dict, gb: float) -> None:
        name, code = job["name"], job["process"].returncode
        seconds = time.monotonic() - job["began"]
        shutil.rmtree(job["data"], ignore_errors=True)
        if code == KILLED and not job["late"] and name not in self.alone:
            self.alone.add(name)
            self.waiting.append(name)
            print(f"           {name} ran out of memory; it will run again alone", flush=True)
            return
        errors = [line for line in job["log"].read_text(errors="replace").splitlines() if "ERROR" in line]
        problem = ""
        if job["late"]:
            problem = f"timed out after {self.options.timeout:.0f} s"
        elif code:
            problem = f"exit code {code}"
        elif errors:
            problem = f"printed {errors[0].strip()} ({len(errors)} in total)"
        if problem:
            self.failed[name] = problem
        else:
            self.passed.append(name)
            self.history[name] = {"seconds": round(seconds, 1), "gb": round(gb, 2)}
        count = len(self.passed) + len(self.failed)
        result = f"FAILED {problem}" if problem else "ok"
        print(f"[{count:3}/{self.total}] {name:32} {seconds:6.1f} s {gb:5.2f} GB  {result}", flush=True)

    def run(self) -> None:
        try:
            while self.waiting or self.running:
                self.fill()
                if not self.reap():
                    time.sleep(0.05)
        finally:
            for pid, job in self.running.items():
                stop(pid)
                job["process"].wait()
            remember(self.history)


def stop(pid: int) -> None:
    """End a test and anything it started; each test leads its own group."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def interrupt(*_: object) -> None:
    raise KeyboardInterrupt


def main() -> int:
    options = parse()
    names = choose(options.names)
    cap(options)
    for request in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(request, interrupt)
    scratch = Path(tempfile.mkdtemp(prefix="skyline-tests-"))
    suite = Suite(options, names, scratch)
    began = time.monotonic()
    try:
        suite.run()
    except KeyboardInterrupt:
        shutil.rmtree(scratch, ignore_errors=True)
        print("\nInterrupted.")
        return 130
    minutes, seconds = divmod(round(time.monotonic() - began), 60)
    print(f"\n{len(suite.passed)} of {suite.total} tests passed in {minutes} min {seconds:02} s.")
    if not suite.failed:
        shutil.rmtree(scratch, ignore_errors=True)
        return 0
    for name, problem in sorted(suite.failed.items()):
        print(f"  {name}: {problem}\n    {scratch / name}.log")
    return 1


if __name__ == "__main__":
    sys.exit(main())
