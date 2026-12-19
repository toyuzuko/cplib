import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable


@unittest.skipUnless(os.name == 'posix', 'requires POSIX process groups')
class RunGuardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        scripts = self.root / 'scripts'
        scripts.mkdir()
        self.guard = [PYTHON, str(shutil.copy(ROOT / 'scripts/run_guard.py', scripts))]
        self.pid = self.root / 'ready'
        # Bounded even if the supervisor fails. Ignore TERM to exercise KILL.
        self.sleeper = [
            PYTHON, '-c',
            'import os, signal, time, pathlib; signal.signal(signal.SIGTERM, signal.SIG_IGN); '
            f'pathlib.Path({str(self.pid)!r}).write_text(str(os.getpid())); time.sleep(10)',
        ]

    def wait_for(self, predicate):
        until = time.monotonic() + 5
        while not predicate():
            self.assertLess(time.monotonic(), until)
            time.sleep(0.03)

    def assert_stopped(self):
        pid = int(self.pid.read_text())

        def gone():
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            return False

        self.wait_for(gone)

    def start(self, command):
        proc = subprocess.Popen([*self.guard, '--', *command], start_new_session=True,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(proc.wait, timeout=5)
        self.addCleanup(proc.kill)
        self.wait_for(lambda: self.pid.exists() and self.pid.stat().st_size)
        return proc

    def test_stdio_and_exit_code(self):
        result = subprocess.run([*self.guard, '--', PYTHON, '-c', 'print(input()); exit(7)'],
                                input=b'hello\n', capture_output=True, timeout=5)
        self.assertEqual(result.stdout, b'hello\n')
        self.assertEqual(result.returncode, 7)

    def test_timeout_and_signal_resistant_descendant(self):
        code = f'import subprocess, time; subprocess.Popen({self.sleeper!r}); time.sleep(10)'
        result = subprocess.run([*self.guard, '--tle', '1', '--', PYTHON, '-c', code], timeout=5)
        self.assertEqual(result.returncode, 124)
        self.assert_stopped()

    def test_lock_and_cancellation(self):
        proc = self.start(self.sleeper)
        for command in (['--status'], ['--', PYTHON, '-c', 'pass']):
            result = subprocess.run([*self.guard, *command], timeout=5)
            self.assertEqual(result.returncode, 75)
        proc.terminate()
        self.assertEqual(proc.wait(timeout=5), 128 + signal.SIGTERM)
        self.assert_stopped()
        subprocess.run([*self.guard, '--status'], check=True, timeout=5)

    def oj_command(self):
        tests = self.root / 'cases'
        tests.mkdir()
        (tests / 'sample.in').write_text('')
        (tests / 'sample.out').write_text('')
        return [PYTHON, str(ROOT / 'scripts/oj_test.py'), 'test', '-d', str(tests),
                '-c', shlex.join(self.sleeper), '--log-file', str(self.root / 'log.json')]

    def test_killed_launcher_cleans_separate_oj_session(self):
        proc = self.start(self.oj_command())
        os.killpg(proc.pid, signal.SIGKILL)
        self.assertEqual(proc.wait(timeout=5), -signal.SIGKILL)
        self.assert_stopped()

    def test_oj_timeout_is_still_tle(self):
        result = subprocess.run([*self.guard, '--', *self.oj_command(), '--tle', '0.5'],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(json.loads((self.root / 'log.json').read_text())[0]['status'], 'TLE')
        self.assert_stopped()
