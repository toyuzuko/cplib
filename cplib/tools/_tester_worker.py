"""Optional deadline enforcement for trusted tester callbacks."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import random
import signal
import subprocess
import sys
import time
from queue import Empty, Queue
from threading import Thread
from types import ModuleType
from typing import Any


def load_module(path_or_name: str, default_file: str) -> ModuleType:
    """Load module from dotted path or *.py* file."""
    target = path_or_name or default_file
    if target.endswith(".py") or os.path.sep in target:
        p = pathlib.Path(target).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Module file not found: {p}")
        name = '_cplib_tester_' + hashlib.sha256(str(p).encode()).hexdigest()
        spec = importlib.util.spec_from_file_location(name, p)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot create spec for {p}")
        mod = importlib.util.module_from_spec(spec)
        previous = sys.modules.get(name)
        sys.modules[name] = mod
        try:
            # Read the current source even when an edited file has the same
            # size and timestamp granularity as a cached bytecode file.
            exec(compile(p.read_bytes(), str(p), 'exec'), mod.__dict__)
        except BaseException:
            if previous is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous
            raise
        return mod
    return importlib.import_module(target)


class Helper:
    """Same callback dispatch for the caller and a persistent isolated process."""

    def __init__(self, module: ModuleType):
        self.module = module
        self.judge: Any = None

    def call(self, method: str, *args: str) -> Any:
        if method in ('InteractiveJudge', 'next_input'):
            if method == 'InteractiveJudge':
                self.judge = self.module.InteractiveJudge()
                message = self.judge.init_input
            else:
                message = self.judge.next_input(*args)
            if not isinstance(message, str):
                raise TypeError('judge message must be a string')
            finished = bool(self.judge.finished)
            return dict(
                message=message,
                finished=finished,
                accepted=finished and bool(self.judge.accepted),
                query_count=getattr(self.judge, 'query_count', None),
                query_limit=getattr(self.judge, 'query_limit', None),
                final_answer=getattr(self.judge, 'final_answer', None),
                protocol_error=getattr(self.judge, 'protocol_error', None),
            )
        if method == 'generate_max_testcase' and not hasattr(self.module, method):
            method = 'generate_testcase'
        func = getattr(self.module, method, None)
        if func is None:
            if method in ('is_valid', 'is_valid_input'):
                return None
            if method == 'is_accepted':
                return args[1] == args[2]
            raise AttributeError(f'{method} is missing')
        value = func(*args)
        if method.startswith('is_'):
            if not isinstance(value, bool):
                raise TypeError('expected a boolean')
        elif not isinstance(value, str):
            raise TypeError('expected a string')
        return value


def _restore(state: Any) -> None:
    random.setstate((state[0], tuple(state[1]), state[2]))


class Worker:
    """One helper per process. Bound pipe I/O as well as callback execution."""

    def __init__(self, path: str):
        self.path = path
        self.requests: Queue[bytes | None] = Queue()
        self.responses: Queue[bytes | Exception] = Queue()
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path))
        self.proc = subprocess.Popen(
            [sys.executable, '-m', 'cplib.tools._tester_worker'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            env=env,
            start_new_session=os.name == 'posix',
        )
        self.thread = Thread(target=self._exchange, daemon=True)
        self.thread.start()

    def _exchange(self) -> None:
        writer, reader = self.proc.stdin, self.proc.stdout
        assert writer is not None and reader is not None
        try:
            with writer, reader:
                while (request := self.requests.get()) is not None:
                    writer.write(request)
                    writer.flush()
                    response = reader.readline()
                    if not response:
                        raise EOFError('callback worker exited')
                    self.responses.put(response)
        except Exception as exc:
            self.responses.put(exc)

    def call(self, method: str, args: tuple[str, ...], deadline: float) -> Any:
        request = (self.path, method, args, random.getstate())
        self.requests.put(json.dumps(request).encode() + b'\n')
        try:
            response = self.responses.get(timeout=max(0, deadline - time.perf_counter()))
        except Empty:
            raise TimeoutError('callback deadline exceeded') from None
        if isinstance(response, Exception):
            raise response
        value, error, state = json.loads(response)
        _restore(state)
        if error:
            raise RuntimeError(error)
        return value

    def close(self) -> None:
        self.requests.put(None)
        if os.name == 'posix':
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            self.proc.kill()
        self.proc.wait()
        self.thread.join(timeout=1)


def _serve() -> None:

    # Reserve a private reply channel even if a helper prints to stdout.
    replies = os.fdopen(os.dup(1), 'w', encoding='ascii')
    os.dup2(2, 1)
    helper = None
    for line in sys.stdin.buffer:
        path, method, args, state = json.loads(line)
        _restore(state)
        try:
            if helper is None:
                helper = Helper(load_module(path, path))
                # Match the in-process suite, which seeds again after imports.
                _restore(state)
            result = helper.call(method, *args)
            response = json.dumps((result, None, random.getstate()))
        except BaseException as exc:
            response = json.dumps((None, f'{type(exc).__name__}: {exc}', random.getstate()))
        print(response, file=replies, flush=True)


if __name__ == '__main__':
    _serve()
