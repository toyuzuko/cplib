# cplib

[日本語](README.ja.md)

Algorithms and data structures for competitive programming in Python.
The library covers graphs and trees, data structures, strings, mathematics,
geometry, sequences, and heuristic utilities.

See the package READMEs and module docstrings for API details, and
`test/library_checker/` and `test/aoj/` for examples.

[`algorithm`](cplib/algorithm/README.md) · [`datastructure`](cplib/datastructure/README.md) · [`geometry`](cplib/geometry/README.md) · [`graph`](cplib/graph/README.md) · [`heuristic`](cplib/heuristic/README.md) · [`mathematics`](cplib/mathematics/README.md) · [`optimization`](cplib/optimization/README.md) · [`sequence`](cplib/sequence/README.md) · [`string`](cplib/string/README.md) · [`tools`](cplib/tools/README.md)

## Setup

Python 3.11 or later is required. PyPy is recommended; `FastIO` requires PyPy.
Run the following commands from the repository directory:

```sh
uv python install
uv sync --locked --group dev
```

## Usage

```python
from cplib.datastructure.dsu import DisjointSetUnion

uf = DisjointSetUnion(5)
uf.merge(0, 1)
assert uf.same(0, 1)
```

Expand your solution into a single file for submission:

```sh
./expander.sh main.py
```

By default, the result is written to `./tmp/main.expanded.py`.
Pass an output path as the second argument, or `-` to write to stdout:

```sh
./expander.sh main.py submission.py
./expander.sh main.py -
```

The expander adds `# Library: https://github.com/toyuzuko/cplib` to the header.
With `--include-original`, it copies the entire input file, including its
comments, into a comment block just below that line.

```sh
./expander.sh --include-original main.py submission.py
```

`--strip-comments` removes unmarked comments, docstrings and other standalone string
literals from both the library and your solution. It keeps strings used as
data, the script header, the repository URL and the copy added by
`--include-original`. This removes type checker directives too and can change
the value of `__doc__`.

```sh
./expander.sh --strip-comments main.py submission.py
./expander.sh --include-original --strip-comments main.py submission.py
```

Start each comment you need to keep with `# keep:` or `#keep:`. This works on
its own line and at the end of a statement.

```python
# keep: https://oeis.org/A000041
initial = [1, 1, 2, 3, 5, 7]  # keep: p(0) through p(5)
```

The expander keeps marked comments in your solution wherever possible. It
moves comments lost during rewriting to the top of the expanded code, along
with all marked comments from each library file that contributes a definition.

## Verification

Verification uses `online-judge-verify-helper` (`oj-verify`) through `verify.sh`.

```sh
./verify.sh run test/library_checker/unionfind.test.py
```

Run `./verify.sh all` to verify all registered problems.
Use `./verify.sh -h` for usage examples and options, including per-case time
limits and parallel execution. Use `./expander.sh -h` for expansion options.

Each run saves the verdicts, elapsed times, and peak memory reported by the
underlying `oj test` command in `tmp/verify/<timestamp>/results.json`, with a
per-file overview in `summary.md`. These are the same measurements used in the
console output; no additional test run or separate per-case measurement is made.
Saved times are in seconds, and memory values are converted to MiB.
Memory measurements require GNU time (`gtime` on macOS). Unavailable measurements
are recorded as `null`; files skipped by the verification cache are not measured.

### Local process management

On macOS and Linux, `verify.sh` uses `python3` to supervise the run. The
default is one worker and a 60-second limit per case. Use `--tle` to change
that limit. The separate `--timeout` option applies only in GitHub Actions.

For a single benchmark input, use the same guard from the repository root.
Repeat this command for each case when comparing implementations.

```sh
python3 scripts/run_guard.py --status
PYTHONPATH=. python3 scripts/run_guard.py --tle 10 -- .venv/bin/python solution.py < case.in > result.out
```

The guard preserves standard streams and returns 124 on a benchmark timeout.
Only one guarded run can hold the checkout lock at a time. A second run or
status check returns 75 while the lock is held. The lock file can remain on
disk after exit. Its presence alone does not indicate a running process.

Interrupt the launcher with Ctrl+C to cancel. A separate supervisor stops
the run's process group and registered judge and solution groups, escalating
to SIGKILL if necessary. It also checks for leftover group members on normal
exit. The guard cannot manage unrelated processes, programs that detach into
their own unregistered sessions, or runs where the supervisor itself is killed.

## License

Original contributions are dedicated to the public domain under
[CC0 1.0 Universal](LICENSE). Implementation references are credited
in the relevant source files.
