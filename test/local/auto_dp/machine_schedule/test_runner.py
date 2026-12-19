from contextlib import chdir
from pathlib import Path

import config
from cplib.tools.tester import run_tester


if __name__ == '__main__':
    with chdir(Path(__file__).resolve().parent):
        if not run_tester(
            num_of_cases=config.NUM_CASES,
            timeout=config.TIMEOUT_SECONDS,
            log_scope='failures',
            stop_on_failure=True,
        ):
            raise SystemExit(1)
