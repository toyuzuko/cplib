"""Supervise a local verification run or a single benchmark case on POSIX."""

from __future__ import annotations

import argparse
import fcntl
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


def acquire_lock():
    directory = ROOT / 'tmp'
    directory.mkdir(exist_ok=True)
    lock = (directory / 'verification.lock').open('a+')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        print('Another verification or benchmark is running in this checkout.', file=sys.stderr)
        sys.exit(75)
    return lock


def stop_group(pgid: int, leader: subprocess.Popen | None = None) -> None:
    """Clean up descendants even if their group leader has already exited."""
    if pgid <= 1:
        raise ValueError('invalid process group')
    try:
        os.killpg(pgid, signal.SIGTERM)
        for _ in range(10):
            time.sleep(0.02)
            if leader is not None:
                leader.poll()
            try:
                os.killpg(pgid, 0)
            except PermissionError:
                # macOS may deny the probe while a group is exiting.
                continue
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError as exc:
        print(f'Cannot stop process group {pgid}: {exc}', file=sys.stderr)


def supervise(parent: int, command: list[str], timeout: float | None) -> int:
    # This supervisor lives outside the caller's process group. Even SIGKILL
    # of the launcher or its entire group leaves us able to clean up.
    cancelled = 0

    def cancel(signum, frame):
        nonlocal cancelled
        cancelled = signum

    for sig in STOP_SIGNALS:
        signal.signal(sig, cancel)

    with acquire_lock():
        if cancelled or os.getppid() != parent:
            return 128 + (cancelled or signal.SIGTERM)
        with tempfile.TemporaryDirectory(prefix='cplib-groups-') as groups:
            active = Path(groups) / 'active'
            active.mkdir()
            env = dict(os.environ, CPLIB_CASE_GROUPS=str(active))
            start = time.monotonic()
            proc = subprocess.Popen(command, env=env, start_new_session=True)
            try:
                while True:
                    if cancelled or os.getppid() != parent:
                        return 128 + (cancelled or signal.SIGTERM)
                    interval = 0.1
                    if timeout is not None:
                        remaining = timeout - (time.monotonic() - start)
                        if remaining <= 0:
                            print(f'Case timed out after {timeout:g}s', file=sys.stderr)
                            return 124
                        interval = min(interval, remaining)
                    try:
                        code = proc.wait(timeout=interval)
                        return code if code >= 0 else 128 - code
                    except subprocess.TimeoutExpired:
                        pass
            finally:
                stop_group(proc.pid, proc)
                proc.wait()
                # oj launches measured cases in separate sessions. Only use
                # registrations from this run, never names or old PID files.
                # Close registration before listing, so a late case cannot
                # start after the supervisor has finished scanning.
                closed = active.rename(Path(groups) / 'closed')
                for entry in closed.glob('case-*'):
                    stop_group(int(entry.name[5:]))


def launch(command: list[str], timeout: float | None) -> int:
    parent = os.getppid()
    pending = 0

    def forward(signum, frame):
        nonlocal pending
        pending = signum

    for sig in STOP_SIGNALS:
        signal.signal(sig, forward)
    child = subprocess.Popen(
        [sys.executable, __file__, '--supervise', str(os.getpid()), str(timeout or 0), *command],
        start_new_session=True,
    )
    while True:
        if os.getppid() != parent:
            pending = signal.SIGTERM
        if pending:
            child.send_signal(pending)
            pending = 0
        try:
            code = child.wait(timeout=0.1)
            return code if code >= 0 else 128 - code
        except subprocess.TimeoutExpired:
            pass


def main() -> int:
    if sys.argv[1:2] == ['--supervise']:
        return supervise(int(sys.argv[2]), sys.argv[4:], float(sys.argv[3]) or None)
    if sys.argv[1:2] == ['--verify']:
        return launch(['uv', 'run', '--locked', 'python', str(ROOT / 'scripts/verify.py'), *sys.argv[2:]], None)
    parser = argparse.ArgumentParser(description='Run one benchmark case with a wall-clock limit.')
    parser.add_argument('--status', action='store_true', help='check for an active guarded run')
    parser.add_argument('--tle', type=float, default=60)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.status:
        with acquire_lock():
            print('No active guarded run in this checkout.')
        return 0
    command = args.command
    if command[:1] == ['--']:
        command = command[1:]
    if not command or not math.isfinite(args.tle) or args.tle <= 0:
        parser.error('supply a positive finite --tle and a command')
    return launch(command, args.tle)


if __name__ == '__main__':
    sys.exit(main())
