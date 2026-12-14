# cplib.tools

[日本語](README.ja.md)

`cplib.tools` contains utility code for I/O, testing, and shared types.

See the [API reference](#api-reference) for signatures, examples and operation costs.

Import helpers from their individual modules. This keeps the PyPy-specific
I/O dependency separate from the portable utilities.

## Contest I/O

[`FastIO`](docs/fastio.md#fastio) shares buffers across its class methods.
With input `3 10 20 30` this PyPy snippet prints `60`.

```python
from cplib.tools.fastio import FastIO

n = FastIO.read_int()
values = FastIO.read_ints(n)
FastIO.writeln(str(sum(values)))
FastIO.flush()
```

Use one buffered reader for stdin. Token reads leave the next separator
unread, so `read_line()` immediately after a token reads the rest of that
line. For a yes/no answer, [`yneos`](docs/misc.md#yneos) formats a boolean.

```python
from cplib.tools.misc import yneos

assert yneos(7 in {3, 7}) == "Yes"
```

## Local testing

Choose a mode for [`Tester`](docs/tester.md#tester) or the convenience
function [`run_tester`](docs/tester.md#run_tester).

| Mode | Inputs | How a result is checked |
| --- | --- | --- |
| `random` | Small cases from the generator | Compare the solution with a reference solver. |
| `stress` | Large generated cases | Check time and execution errors, plus `judge.is_valid` when provided. |
| `cases` | Saved `*.in` files | Compare with matching `*.out` files when present. Otherwise use the stress checks. |

[`record_cases`](docs/tester.md#record_cases) saves inputs for replay.
For reusable generic algorithms, [`Comparable`](docs/type.md#comparable)
describes the ordering operation expected of keys.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package tools
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`fastio.py`](docs/fastio.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FastIO`](docs/fastio.md#fastio) | class | Buffered input/output for PyPy contest scripts. |

### [`misc.py`](docs/misc.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`yneos`](docs/misc.md#yneos) | function | Convert a boolean into ``'Yes'`` or ``'No'``. |

### [`tester.py`](docs/tester.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Result`](docs/tester.md#result) | class | Outcome of one testcase executed by ``Tester``. |
| [`OutputType`](docs/tester.md#outputtype) | class | Type of a log fragment captured during testcase execution. |
| [`Output`](docs/tester.md#output) | class | One typed log fragment collected during testcase execution. |
| [`CaseData`](docs/tester.md#casedata) | class | One non-interactive testcase input and optional expected output. |
| [`MainRun`](docs/tester.md#mainrun) | class | Result of one ``main.py`` subprocess execution. |
| [`Tester`](docs/tester.md#tester) | class | Run generated, fixed, or interactive local testcases. |
| [`run_tester`](docs/tester.md#run_tester) | function | Run `Tester` with keyword arguments. |
| [`record_cases`](docs/tester.md#record_cases) | function | Generate fixed input/output files for ``cases`` mode. |

### [`type.py`](docs/type.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Comparable`](docs/type.md#comparable) | class | Protocol for types that define a strict weak ordering. |

<!-- END GENERATED API -->
