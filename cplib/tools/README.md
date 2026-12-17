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

## Automatic DP search

Use [auto_dp](docs/auto_dp.md#auto_dp) to choose a model and search limits.
Give it a deterministic small solver, any known answers and a time budget.
For example, count differing bits in two arrays by reading pairs of bits.

```python
from itertools import product
from cplib.tools.auto_dp import auto_dp

def naive(pairs):
    return sum(x != y for x, y in pairs)

r = auto_dp(naive, product(range(2), range(2)), mod=998244353,
            checks=[([(0, 1)] * 100, 100)], time_limit=5)
print(r.report())
if r.fit is not None:
    assert r.evaluate(zip([0, 1, 0], [0, 0, 1])) == 2
    assert r.validate([([(0, 1), (1, 1)], 1)])
    source = r.generate_code(standalone=True)
```

| Input | Search mode |
| --- | --- |
| Terms from index zero | Pass an iterable, or use `kind="sequence"` for a function of n. Set `max_n` to the largest required index. |
| Function and alphabet | Try linear transitions, max-plus scores and, for integer alphabets, interpolation on a subset of the symbols. Coefficient lists select FPS. |
| Integer weights | A function without an alphabet or index hint selects `weights`. Set `options=DPSearchOptions(nodes=(1, 2, 3, 4))` to restrict the oracle to positive weights. |
| Tree | Use `kind="tree"` for postfix trees, or select `tree_format="adjacency"`, `"edges"` or `"parent"` for rooted trees with optional vertex and edge labels. |
| Weighted labels | Give a label alphabet and `weights` for polynomial outputs. |
| Independent choices | Give `choices=k` for sums by sorted rank. |
| Optimization | Use `kind="max_plus"` or `kind="min_plus"` with the original scores and `None` for unreachable cases. |
| Integer predicate | Use `kind="digits"`, `base` and `arity`. Call `sum_ranges` with one inclusive interval per coordinate. |
| Stationary transitions | Use `kind="states"` with `initial` and optional `accept`, or `kind="simulation"` for deterministic integer vectors. |
| Subset score | Use `kind="subsets"` and specify both `size` and `choose` for one coefficient. Omit both for all coefficients. |
| Several outputs | Use `kind="vector"` for a fixed list of scores, or `kind="moments"` to learn powers of one score. |

Specify `mod` for modular counting. Omitting it allows integer optimization
as well as counting modulo 998244353. Explicit `kind="word"` and `kind="fps"`
restrict the model family. A scalar `order_bound` or `equation`, or a
`dimension_bound` for words and trees, must be independently justified.
Weights also need a trusted `degree_bound` for a certificate.

The search caches each distinct oracle input, grows the prefix or enumeration
depth and tries different degrees. It tests longer inputs, unusual patterns
and seeded random cases, prioritizing disagreements between candidates.
A counterexample is retained across retries. Only user-supplied checks
outside the fit and holdout count towards `VALIDATED`. Generated probes
alone cannot establish correctness.

The default 10-second limit is soft. A running oracle call or fit can
exceed it. The search stops on a successful round and reports `FAILED`
on a timeout. Set [DPSearchOptions](docs/auto_dp.md#dpsearchoptions)
to cap input sizes, including extra probes, for expensive oracles.
Use `verbose=True` to follow the search on stderr. The underlying fit is
available as `r.fit`. The generated solver contains no search loop.

| Input or objective | AtCoder examples using `auto_dp` |
| --- | --- |
| Sequence | [ABC247 F](../../test/atcoder/abc247f/auto.py), [ARC066 D](../../test/atcoder/arc066b/auto.py) |
| Binary word and integer weights | [ABC310 E](../../test/atcoder/abc310e/auto.py), [ABC288 F](../../test/atcoder/abc288f/auto.py), [ARC116 B](../../test/atcoder/arc116b/auto.py) |
| Optimization and trees | [ARC156 A](../../test/atcoder/arc156a/auto.py), [DP P](../../test/atcoder/dpp/auto.py) |
| Polynomial outputs and sorted ranks | [ABC231 G](../../test/atcoder/abc231g/auto.py), [ABC481 G](../../test/atcoder/abc481g/auto.py) |

Use `strategy="active"` to refine a word model with counterexamples. For a fitted linear word model, `sum_choices` expands independent alternatives, `expectation` normalizes each row of weights, and `sum_subsequences` counts position subsets. Use `segment_tree` or `evaluate_runs` with linear, max-plus or min-plus word models.

See [ABC104 D](../../test/atcoder/abc104d/auto.py) for wildcard sums, [ABC473 F](../../test/atcoder/abc473f/auto.py) for interval queries, [ABC138 F](../../test/atcoder/abc138f/auto.py) for digit bounds and [ABC204 F](../../test/atcoder/abc204f/auto.py) for state enumeration. [ABC471 E](../../test/atcoder/abc471e/auto.py) and [ARC231 E](../../test/atcoder/arc231e/auto.py) illustrate subset padding and interpolation on increasing inputs.

## Finding a fast DP evaluator

Give [`auto_guess`](docs/auto_dp.md#auto_guess) an iterator starting at
`dp[0]` and any known answers for the same fixed parameters. This example
counts binary strings without adjacent ones, including the empty string.

```python
from cplib.tools.auto_dp import auto_guess

def counts():
    zero, one = 1, 0
    while True:
        yield zero + one
        zero, one = (zero + one) % 998244353, zero

result = auto_guess(counts(), checks=[(30, 2178309)], max_n=10**18)
assert result.status == 'VALIDATED'
assert result.evaluate(10) == 144
print(result.report())
source = result.generate_code()
```

The default search reads 20 terms, fits on the first 16 and checks the
remaining four. It doubles the budget on failure or disagreement up to
`max_terms`. A list or tuple supplies its full prefix up to that cap.
Only checks outside the consumed prefix count as external. Keep fresh
cases for `result.validate(checks)` after selection.

| Status | Interpretation |
| --- | --- |
| `PROVEN` | Conditional on a supplied linear `order_bound` or trusted `equation`. Here two states justify `order_bound=2`. |
| `VALIDATED` | The fit passed the holdout and at least one external check. Coincidences remain possible. |
| `CONJECTURED` | Only the local holdout was available. |
| `AMBIGUOUS` | Surviving candidates predict different values. Supply more terms or checks. |
| `FAILED` | No candidate survived. Inspect `report()` for conflicts or singularities. |

The last two statuses block evaluation and export. The other results
produce a solver reading one nonnegative index. Use `generate_code()`
for source with cplib imports or `generate_code(standalone=True)` for
a submission expanded by this checkout's `expander.sh`.

## Reference sequences and algebraic equations

By default `auto_guess` also searches for rational multiples of eight
[known sequences](../mathematics/docs/known_sequences.md#find_known_sequence_relation).
Use `known_sequences=('catalan',)` to test only one reference or `()` to
skip these fits. First-order polynomial recurrences expose the rational
forward ratio in `report()` when there is no singular restart.

Set `max_power` to try fitting an algebraic equation on the training terms.
The conversion certifies a recurrence for that equation. To assert the
equation itself, pass `equation` and at least the constant term. An iterator
then supplies only that term. The branch must be simple.

```python
from cplib.tools.auto_dp import auto_guess

result = auto_guess([1], equation=[[1], [-1], [0, 1]], max_n=10**6)
assert result.status == 'PROVEN' and result.evaluate(10) == 16796
```

## Learning transitions

`auto_guess` also tries digit transitions in bases 2 and 10. Pass
`bases=(2, 3)` to change the search or `bases=()` to disable it.
For a word oracle, use [`auto_guess_word`](docs/auto_dp.md#auto_guess_word).

```python
from cplib.tools.auto_dp import auto_guess_word

result = auto_guess_word(lambda s: s.count('a'), 'ab', dimension_bound=2)
assert result.status == 'PROVEN'
assert result.evaluate('aba') == 2
source = result.generate_code()
```

The oracle must handle the empty word. The last length is reserved for
validation. With `dimension_bound=D`, a rank-d fit must reach D or agree
on every word through length D+d-1. This bound follows by considering
the reachable space of the difference of the two representations.
The generated solver reads a single line. See the [mathematics guide](../mathematics/README.md)
for repeated blocks and range products.

For a finite set of possible values, pass the alphabet directly.
The oracle receives tuples. Inputs to `evaluate` and the words in `checks`
can be lists or one-shot iterators.

```python
from cplib.tools.auto_dp import auto_guess_word

result = auto_guess_word(sum, {1, 3, 7}, max_length=4, checks=[([7]*20, 140)])
assert result.status == "VALIDATED"
assert result.evaluate(iter([1, 7, 3])) == 11
```

Generated solvers read raw text for a string alphabet and space-separated
integers for an integer alphabet. For other literal symbols, provide a
Python list or tuple on one line, for example `[(0, 1), (1, 0)]`.
Custom hashable objects work in memory. Code generation requires symbols
that round-trip through `ast.literal_eval`.

For integer inputs, [`auto_guess_weights`](docs/auto_dp.md#auto_guess_weights)
also assumes a degree bound when claiming a proof. Its generated solver
reads one line of space-separated integers.

```python
from cplib.tools.auto_dp import auto_guess_weights

result = auto_guess_weights(sum, 1, checks=[([9, -3], 6)])
assert result.status == 'VALIDATED'
assert result.evaluate([100, -20, 1]) == 81
```

For polynomial outputs with weighted symbols, call
[auto_guess_weighted_fps](docs/auto_dp.md#auto_guess_weighted_fps).
The oracle receives a tuple of (symbol, weight) pairs. Use
`weight_degree` for the dependence on each weight and `max_degree`
for the transition degree in the output variable. The generated solver
reads a Python list of pairs on one line.

```python
from cplib.tools.auto_dp import auto_guess_weighted_fps
from math import prod

def naive(word):
    return [0]*len(word) + [prod(w for _, w in word)]

r = auto_guess_weighted_fps(naive, "a", checks=[([("a", 3)], [0, 3])])
assert r.status == "VALIDATED"
assert r.evaluate([("a", 5), ("a", 7)]) == [0, 0, 35]
```

### Automatic weighted FPS and rank sums

Pass a label alphabet and `weights` to search the weight degree and the
FPS transition degree independently. The oracle receives a tuple of
(label, integer) pairs. The search uses a bounded prefix of the weights
in priority order. Choose points distinct modulo the prime. It tests
unused weights before accepting a smaller grid. With few weights it can
also fit an ordinary FPS over the full product alphabet. Set
`kind="weighted_fps"` to require interpolation, with small nonnegative
probes by default. Include independent checks for extrapolation.

```python
from math import prod
from cplib.tools.auto_dp import auto_dp

def weighted(word):
    return [0]*len(word) + [prod(w*w+1 for _, w in word)]

r = auto_dp(weighted, "a", weights=range(10**9))
assert r.evaluate([("a", 10)]) == [0, 101]
assert r.sum_products([("a", 2)], [(1, [2])]) == [0, 0, 25]
```

For independent choices, set `choices=k` or `kind="order_statistics"`
with default k=2. The oracle receives a list of k-tuples and returns one
sum per sorted rank. Probes use increasing positive entries within each
row and allow ties between rows. Use a prime larger than k. The solver
interpolates a common polynomial score on single rows, moves one entry
without crossing another and learns linear rank factors from output
differences. It checks full outputs on fresh rows. Finite checks cannot
prove independence or polynomiality.

```python
from itertools import product
from cplib.tools.auto_dp import auto_dp

def ranks(rows):
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(x*x for x in col) for col in columns]

r = auto_dp(ranks, choices=3)
assert r.evaluate([(1, 2, 3)]) == [14]
```

The generated rank solver reads n followed by n rows and prints one
answer per line. It retains trailing zeros. See the
[ABC481 G example](../../test/atcoder/abc481g/auto.py). If the rank
distribution is known, call
[sum_order_statistics](../mathematics/docs/power_sum.md#sum_order_statistics)
directly with a score function.

### Other input and output shapes

Use [auto_guess_tree](docs/auto_dp.md#auto_guess_tree) for rooted trees.
The default `tree_format="postfix"` uses the alphabet for leaves and
`operations` for joins. The defaults are `x` and `*`.
`max_nodes` counts binary operations. Only an exact match between the
observed rank and a trusted bilinear dimension bound gives `PROVEN`.
[auto_guess_max_plus](docs/auto_dp.md#auto_guess_max_plus) and
[auto_guess_fps](docs/auto_dp.md#auto_guess_fps) provide empirical checks
for optimization and polynomial outputs. All three reserve the last size
for validation and count only larger cases as external checks.

```python
from cplib.tools.auto_dp import auto_guess_tree, auto_guess_max_plus, auto_guess_fps

tree = auto_guess_tree(lambda t: t.count("x"), dimension_bound=2)
assert tree.status == "PROVEN" and tree.evaluate("xxx**") == 3
score = auto_guess_max_plus(lambda w: -w.count("b"), "ab", checks=[("b"*100, -100)])
assert score.status == "VALIDATED"
series = auto_guess_fps(lambda w: [1, len(w)], "a")
assert series.evaluate("aaa") == [1, 3]
```

For graph inputs, `auto_dp` and `auto_guess_tree` accept the same
`tree_format` for the oracle, checks, evaluation and generated solver.
The oracle receives a fresh list with vertices numbered in preorder
from root 0. Its answer must be invariant under renumbering that preserves
labels and child order.
For an n-vertex tree, `max_nodes` counts the n-1 edges.

| Format | Three-vertex path | Child order |
| --- | --- | --- |
| `"adjacency"` | `[[1], [0, 2], [1]]` | Neighbour order, skipping the parent |
| `"edges"` | `[(0, 1), (1, 2)]` | Input order of undirected edges |
| `"parent"` | `[-1, 0, 1]` | Increasing vertex number |

```python
from cplib.tools.auto_dp import auto_dp

# Count the children of the root.
r = auto_dp(lambda g: len(g[0]), tree_format="adjacency",
            checks=[([list(range(1, 21))] + [[0]]*20, 20)])
assert r.evaluate([[1], [0, 2], [1]]) == 1
assert r.evaluate([(0, 1), (1, 2)], tree_format="edges", root=1) == 2
assert r.evaluate([1, -1, 1], tree_format="parent") == 2
```

Evaluation uses root 0 for adjacency and edge lists unless you pass
`root`. A parent array includes every vertex and marks the root with -1.

Use `alphabet` (`leaves` in `auto_guess_tree`) for the possible vertex
labels and `operations` for the possible edge labels. These finite sets may
overlap in graph formats. A single symbol keeps that part of the input
unlabelled. With multiple vertex types, write `naive(tree, labels)`.
The labels are a string for a string alphabet, otherwise a tuple, indexed
by vertex. Use `r.evaluate(tree, labels=values)` or `r.evaluate((tree, values))`.
In `checks` and `validate`, use `((tree, values), answer)`.

With multiple edge types, give each edge as `(u, v, w)` in an edge list.
Use `(v, w)` at u and `(u, w)` at v in adjacency lists. A parent entry
is `(parent, w)` with `(-1, None)` at the root. Without vertex labels
the oracle still takes just the tree.

```python
from cplib.tools.auto_dp import auto_dp

def total(edges, labels):
    return sum(labels) + sum(w for u, v, w in edges)

r = auto_dp(total, [0, 1], operations=[0, 1], tree_format="edges",
            dimension_bound=2)
edges = [(0, 1, 1), (1, 2, 0)]
assert r.evaluate(edges, labels=[1, 0, 1]) == 3
assert r.validate([((edges, [0, 0, 1]), 2)])
```

Generated solvers read one tree or word per invocation. For graph formats,
write a Python literal on one line, either `tree` or `(tree, labels)`. An
unreachable score prints as `None`. Polynomial answers print as space-separated
coefficients with trailing zeros removed. The zero polynomial prints a blank line.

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

### [`auto_dp.py`](docs/auto_dp.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`GuessResult`](docs/auto_dp.md#guessresult) | class | Search outcome with validation counts, candidate costs and rejection reasons. |
| [`auto_guess`](docs/auto_dp.md#auto_guess) | function | Search for a fast evaluator of a zero-based scalar DP over a prime field. |
| [`WordGuessResult`](docs/auto_dp.md#wordguessresult) | class | Word search outcome with the fitted automaton or a reason for failure. |
| [`auto_guess_word`](docs/auto_dp.md#auto_guess_word) | function | Infer letter matrices and reserve the entire last length for validation. |
| [`WeightGuessResult`](docs/auto_dp.md#weightguessresult) | class | Search result for integer weights with polynomial transitions. |
| [`auto_guess_weights`](docs/auto_dp.md#auto_guess_weights) | function | Fit polynomial transitions, holding out the last length of the interpolation grid. |
| [`StructuredGuessResult`](docs/auto_dp.md#structuredguessresult) | class | Search outcome for trees, max-plus scores or polynomial answers. |
| [`auto_guess_tree`](docs/auto_dp.md#auto_guess_tree) | function | Hold out trees with exactly max_nodes operations and learn on smaller postfix trees. |
| [`auto_guess_max_plus`](docs/auto_dp.md#auto_guess_max_plus) | function | Learn integer max-plus scores and validate all words of the last length. |
| [`auto_guess_fps`](docs/auto_dp.md#auto_guess_fps) | function | Learn polynomial matrices and compare full coefficient lists on the last length. |
| [`auto_guess_weighted_fps`](docs/auto_dp.md#auto_guess_weighted_fps) | function | Learn FPS transitions on (symbol, weight) pairs and hold out the last length. |
| [`OrderStatisticResult`](docs/auto_dp.md#orderstatisticresult) | class | Recovered score polynomial and rank factors for independent choices. |
| [`DPSearchOptions`](docs/auto_dp.md#dpsearchoptions) | class | Optional ceilings for auto_dp, including extra validation inputs. |
| [`DPWordTree`](docs/auto_dp.md#dpwordtree) | class | Dynamic transition products for word, max-plus and min-plus models. |
| [`DPSearchResult`](docs/auto_dp.md#dpsearchresult) | class | Selected fit, search history and measurements from one auto_dp call. |
| [`auto_dp`](docs/auto_dp.md#auto_dp) | function | Search for a DP evaluator under a soft time budget, caching oracle answers. |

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
