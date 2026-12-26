# Project-wide API changes

- Prefer grouping closely related implementations and regression tests in
  existing files. Consolidate related files when practical and avoid a
  separate module for each variant.
- Avoid module-level private functions and classes throughout cplib where
  practical. Follow `MaximumWeightMatching` by keeping private methods on the
  owning class. Nest dedicated helper classes there, and keep helpers used
  by a single function local to that function.
- Before keeping a shared helper at module scope, consider whether it has a
  useful standalone contract worth exposing as a documented, tested public
  API. Keep shared implementation details private when appropriate.
- Breaking changes are allowed throughout cplib. Keep the library internally
  consistent and update affected exports, callers, examples, tests and docs
  together. Compatibility wrappers are optional.
- Record user-visible API changes in `CHANGELOG.md`, including the replacement
  for any renamed or removed entry point.

# Explaining mathematics and algorithms

- Assume familiarity with high school mathematics and introductory
  university linear algebra and calculus. Assume little prior knowledge of
  abstract linear algebra, mathematical analysis, or number theory.
- When introducing an unfamiliar concept, start with a plain-language
  definition and a small concrete example the user can work through by
  hand. Explain new notation as it appears. Use the example to show how
  the general rule works and why it matters for the problem.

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
