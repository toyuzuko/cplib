"""Run oj test with supervised case groups, retaining GNU time's RSS data."""

import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import time
from types import SimpleNamespace

from onlinejudge_command import utils
from onlinejudge_command.main import main

from run_guard import stop_group


def run_case(command_str, *, stdin=None, timeout=60, gnu_time=None):
    # oj 11.5.1 calls this for each solution. Keep its return shape and
    # timeout sentinel while ensuring that the real process is always reaped.
    command = shlex.split(command_str)
    env = os.environ.copy()
    groups = env.pop('CPLIB_CASE_GROUPS', None)
    with tempfile.NamedTemporaryFile() as rss:
        if gnu_time:
            command = [gnu_time, '-f', '%M', '-o', rss.name, '--', *command]
        if groups:
            # Register *before* exec, even if oj dies during Popen. The shell
            # keeps its PID across exec and never interprets command arguments.
            register = ': > "$1/case-$$" || exit 1; shift; exec "$@"'
            command = ['/bin/sh', '-c', register, 'case', groups, *command]
        start = time.perf_counter()
        proc = subprocess.Popen(command, stdin=stdin, stdout=subprocess.PIPE, start_new_session=True, env=env)
        entry = Path(groups) / f'case-{proc.pid}' if groups else None
        try:
            answer, _ = proc.communicate(timeout=timeout if timeout is not None else 60)
            result = proc
        except subprocess.TimeoutExpired:
            answer = None
            result = SimpleNamespace(returncode=None)
        finally:
            stop_group(proc.pid, proc)
            proc.wait()
            proc.stdout.close()
            if entry:
                entry.unlink(missing_ok=True)
        elapsed = time.perf_counter() - start
        rss.seek(0)
        lines = rss.read().splitlines()
        memory = int(lines[-1]) / 1000 if lines and lines[-1].isdigit() else None
        return {'answer': answer, 'elapsed': elapsed, 'memory': memory}, result


if __name__ == '__main__':
    utils.exec_command = run_case
    main()
