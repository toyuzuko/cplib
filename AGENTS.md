# Project-wide API changes

- Breaking changes are allowed throughout cplib. Keep the library internally
  consistent and update affected exports, callers, examples, tests and docs
  together. Compatibility wrappers are optional.
- Record user-visible API changes in `CHANGELOG.md`, including the replacement
  for any renamed or removed entry point.

# Local verification and benchmarks

- Run Library Checker and AOJ tests through `./verify.sh run PATH --tle SECONDS`.
  Use the default single worker unless the user explicitly requests parallelism.
  Avoid starting a second verification or benchmark while one is running.
- For cached inputs, expanded solutions, and temporary benchmark programs,
  launch **each case** through the guard, including from Python benchmark loops.
  For example, from the repository root, run
  `PYTHONPATH=. python3 scripts/run_guard.py --tle 10 -- .venv/bin/python solution.py < case.in > result.out`.
  Pass stdin and stdout as files for large cases. Keep a finite per-case limit
  and measure inside the guard if wrapper startup time matters.
- Check for active runs before starting and after cancellation or failure.
  Use `python3 scripts/run_guard.py --status` for this checkout. If a previous
  run may have bypassed the guard, inspect PID, PPID, PGID, elapsed time, RSS
  and command with `ps -axo pid,ppid,pgid,etime,rss,command` where available.
  Never kill processes by interpreter name or assume that another session's
  processes belong to this task.
- A busy guard exits with code 75. Wait for the current run to finish.
  Do not remove the lock file or bypass the guard. To cancel your own run,
  interrupt the launcher and let the supervisor finish cleanup.

# Local reports

- Keep reports and explanatory documents written for the user under the
  Git-ignored `output/` directory by default. Use `output/md/` for Markdown.
- Keep `cplib.tools` README examples focused on the API. Put contest problem
  analyses in the local reports and keep public links independent of `output/`.
