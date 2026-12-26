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

## Automatic reductions and finite searches

[auto_qubo](docs/auto_qubo.md#auto_qubo) maximizes or minimizes
a sum of integer scores on individual bits and pairs of bits. Use `fixed`
for known bits. Substituting them gives a quadratic unconstrained binary optimization
(QUBO) problem. The solver eliminates variables with at most two neighbors, then
tries a minimum cut on the remaining variables after suitable bit flips.

If the flips are inconsistent, `auto_qubo` tries [variable elimination](../optimization/docs/elimination.md#variable_elimination)
on an automatic [tree decomposition](../graph/docs/treewidth.md#tree_decomposition).
The `treewidth_dp` method reports the width found on the remaining graph
and the total number of bag assignments in `states`. The search may miss
a narrower decomposition. The default limits are `max_width=12` and
`max_states=1 << 22`. If the DP exceeds either limit, exact weighted
Max-SAT can still solve up to `max_sat_variables=16` remaining bits.
Set both `max_states` and `max_sat_variables` to zero to disable these steps.

```python
from itertools import combinations

from cplib.tools.auto_qubo import auto_qubo

edges = [(i, (i+1) % 3, lambda x, y: x != y) for i in range(3)]
r = auto_qubo(3, pairwise=edges)
assert (r.method, r.value) == ('elimination_dp', 2)

clique = [(i, j, lambda x, y: x != y) for i, j in combinations(range(4), 2)]
r = auto_qubo(4, pairwise=clique)
assert (r.method, r.width, r.value) == ('treewidth_dp', 3, 4)
```

`PROVEN` gives an optimal value and an assignment in the original bit order.
`FAILED` means the enabled methods could not solve the remaining problem.
Use `auto_qubo` when you know the local scores. Use `auto_dp` to infer
transitions from a solver for small inputs, including rooted trees.

The searches below share the interface of [auto_dp](docs/auto_dp.md#auto_dp).
Pass trusted answers as `checks`, set a soft `time_limit` in seconds and use
`verbose=True` to trace the search. Inspect `status`, `method`, `fit` and
`report()`. Call `evaluate(x)` for one input or `validate(checks)` to test
fresh inputs. `FAILED` and `AMBIGUOUS` disable evaluation.
`CONJECTURED` and `VALIDATED` both require independent justification.

[auto_sequence](docs/auto_dp.md#auto_sequence) takes a function of
a zero-based index or an iterable of terms. It returns the same
`DPSearchResult` as `auto_dp`. Omit `mod` for integer formulas or specify a
prime for modular recurrences. Through `auto_dp`, use `kind='sequence', mod=0`
for integers. Both sequence and range searches accept `DPSearchOptions`.

```python
from cplib.tools.auto_dp import DPSearchOptions, auto_sequence

r = auto_sequence(lambda n: n // 3, options=DPSearchOptions(max_terms=90))
assert r.validate([(100, 33)])
assert auto_sequence(lambda n: 2**n, mod=101, order_bound=1).evaluate(10) == 14
```

[auto_range](docs/auto_dp.md#auto_range) uses zero-based half-open
intervals. For static queries, `solve` uses prefix sums for sums, Mo's
algorithm for additive frequency polynomials and a segment tree for other
summaries. Set `update='set'` or `update='swap'` to require a tree.
An alphabet selects a modular word model. Integer probes include negative
values. Use `kind='multiset'` for nonnegative labels and a frequency tracker.

```python
from cplib.tools.auto_dp import auto_range

r = auto_range(lambda a: len(set(a)))
assert r.solve([2, 3, 2], [(0, 3), (1, 2)]) == [2, 1]
tracker = r.tracker()
assert [tracker.add(2), tracker.add(2), tracker.remove(2)] == [1, 1, 1]
tree = auto_range(sum, update='set').segment_tree([2, 3, 2])
tree.set(0, 5)
assert tree.evaluate(0, 2) == 8
```

[auto_greedy](docs/auto_greedy.md#auto_greedy) compares greedy rules with
an exact solver on small inputs. Use `score(ordered_items)` for a single
sort, `simulate(items, priority)` for repeated decisions, or `rules` for
named solvers. You can combine them in one search. The search tries both
directions for each key and keeps the first counterexample to each rejected
rule. Check ties and prove the surviving rule separately.

```python
from cplib.tools.auto_greedy import auto_greedy

r = auto_greedy(min, [(1, 2), (2, 1)], score=lambda a: a[0])
assert r.evaluate([3, 4, 1]) == 1


def simulate(items, priority):
    q = priority.queue(items)
    total = 0
    while len(q) > 1:
        merged = q.pop() + q.pop()
        total += merged
        q.push(merged)
    return total


# For three items, the cost is the total plus the sum of the two smallest.
r = auto_greedy(lambda a: 2*sum(a) - max(a), [(1, 2, 4)], simulate=simulate)
assert r.method == 'value min' and r.evaluate([1, 2, 4, 8]) == 25
```

The simulation supplies legal actions, state changes and a stopping condition.
The search chooses a single priority for the entire run. Use
[`priority.choose(actions)`](docs/auto_greedy.md#greedyprioritychoose) to
recompute keys at each step. For example, `priority.choose(range(n), features=loads.__getitem__)`
returns an index using the current loads. For fixed keys and a changing
set of actions, [`priority.queue(items)`](docs/auto_greedy.md#greedypriorityqueue)
creates a [stable heap](../datastructure/docs/queue.md#keyedpriorityqueue)
with logarithmic insertion and removal. Ties favor the first candidate
encountered or inserted. Reuse a unique generated priority via `r.priority`.

## Automatic DP search

Use [auto_dp](docs/auto_dp.md#auto_dp) to choose a model and search limits.
Give it a deterministic small solver, any known answers and a time budget.
For example, count differing bits in two arrays by reading pairs of bits.

```python
from itertools import product

from cplib.tools.auto_dp import auto_dp


def naive(pairs: tuple[tuple[int, int], ...]) -> int:
    return sum(x != y for x, y in pairs)

r = auto_dp(naive, product(range(2), range(2)), mod=998244353,
            checks=[([(0, 1)] * 100, 100)], time_limit=5)
print(r.report())
if r.fit is not None:
    assert r.evaluate(zip([0, 1, 0], [0, 0, 1])) == 2
    assert r.validate([([(0, 1), (1, 1)], 1)])
    source = r.generate_code(minimal=True)
```

Choose the input structure with `kind`, the calculation with `objective` and the
result format with `output`. All three default to `"auto"`. The result's
`method` reports the algorithm selected by the search.

| Input | Search mode |
| --- | --- |
| Terms from index zero | Pass an iterable, or use `kind="sequence"` for a function of n. Set `max_n` to the largest required index. |
| Finite alphabet | Pass the alphabet as the second argument. For scalar scores, `kind="word"` selects linear transitions by default. Leaving `kind` out also allows integer optimization and interpolation on integer alphabets. |
| Integer weights | A function without an alphabet or index hint selects `kind="weights"`. Use `domain="positive"` for positive integers. |
| Tree | Use `kind="tree"` for postfix trees, or select `tree_format="adjacency"`, `"edges"` or `"parent"` for rooted trees with optional vertex and edge labels. |
| Integer scores | Use `kind="digits"`, `base` and `arity`. Pass one interval per coordinate to `sum_ranges`. Set `inclusive=True` to include the right endpoints. |
| Stationary transitions | Use `kind="states"` with `initial` and optional `accept`, or `kind="simulation"` for deterministic integer vectors. |

Use `objective="sum"` or specify `mod` for modular counting (default modulus
998244353). For integer optimization on words, use `objective="max"` or
`objective="min"` without `mod`. Return the original score and use `None` for
unreachable cases.

Use `output="scalar"` for one score. A list returned by a word oracle is
interpreted as polynomial coefficients (`output="fps"`) by default. Choose
`output="vector"` for fixed-width scores, including trailing zeros. Digit
oracles infer scalar or vector output. For a scalar word or digit score x,
`moments=k` learns the vector of powers from 0 through k.

With `output="vector"`, return a nonempty list or tuple of integers of the
same length for every input. Use the same length in `checks`. Evaluation
returns a list and generated solvers print the components on one line.
For `tree` and `weights`, one set of transitions produces all scores.
`dimension_bound` bounds the shared state dimension. The output length
can differ from this dimension. For trees, a certificate requires the
observed rank to equal the bound. The tree automaton's `evaluate` returns
the first component. Use `r.evaluate` for the full vector.

```python
from cplib.tools.auto_dp import auto_dp

tree = auto_dp(lambda t: (t.count("x"), t.count("*")), kind="tree", output="vector")
assert tree.evaluate("xxx**") == [3, 2]

weights = auto_dp(lambda w: (sum(w), len(w), 0), kind="weights", output="vector")
assert weights.evaluate([4, -1, 5]) == [8, 3, 0]
```

For `kind="sequence"`, each term is a vector. The search fits each
component using the same prefix and applies `order_bound` to each one.
`equation` requires a scalar sequence. For `kind="states"`, supply
`accept(state)` returning a vector of terminal weights. The search
enumerates reachable states once and sums each component separately.

Use `output="per_element"` when the number of scores follows the input
size. Return one integer per position for `word` and `weights`, including
`[]` for empty input. For graph trees, return one score per vertex in
vertex number order. For postfix trees, consistently return either one
score per leaf or one per token, including operators. Use the same order
in `checks`. The generated solver prints all residues on one line.

```python
from itertools import accumulate
from cplib.tools.auto_dp import auto_dp

prefix = auto_dp(lambda w: list(accumulate(w)), kind="weights", output="per_element")
assert prefix.evaluate([4, -1, 5]) == [4, 3, 8]

suffix = auto_dp(lambda w: [w[i:].count("a") for i in range(len(w))],
                 "ab", kind="word", output="per_element")
assert suffix.evaluate("abba") == [2, 1, 1, 1]

children = auto_dp(lambda p: [p.count(i) for i in range(len(p))],
                   tree_format="parent", output="per_element")
assert children.evaluate([2, 2, -1, 0]) == [1, 0, 2, 0]
```

Scores may depend on each other and on the entire input. The search learns
one rule for a distinguished position. For words and weights it combines
linear prefix and suffix states. For trees it learns bilinear joins with
and without a distinguished vertex, then passes information up and down
the tree. With fixed dimensions and polynomial degree, evaluation takes
O(n) time and space for all n scores. Each state dimension must stay
bounded as the input grows. A trusted `dimension_bound` applies to each of
the two dimensions shown in `r.report()`. Weights also require a trusted
`degree_bound` for certification. Use `r.evaluate` for these models.

For integer weights, `subsets=True` sums a score over subsets of every size.
Pass `size=n, choose=k` to get only the sum over k selected positions in an
input of length n. For sums by sorted rank, use
[`auto_guess_order_statistics`](docs/auto_dp.md#auto_guess_order_statistics).

```python
from cplib.tools.auto_dp import auto_dp

assert auto_dp(len, "ab", moments=2).evaluate("aba") == [1, 3, 9]
assert auto_dp(sum, subsets=True).evaluate([1, 2, 3]) == [0, 6, 12, 6]
assert auto_dp(sum, size=3, choose=2).evaluate([1, 2, 3]) == 12
```

A scalar `order_bound` or `equation`, or a
`dimension_bound` for words and trees, must be independently justified.
Weights also need a trusted `degree_bound` for a certificate.

When a ceiling is omitted, `auto_dp` uses at least twice `order_bound` for
`max_terms`, at least `dimension_bound` for `max_dimension` and at least
`degree_bound` for `max_degree`. The usual limits are 256, 32 and 6.
Explicit ceilings, interpolation nodes, input sizes and time budgets
are preserved.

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

For `FAILED` or `AMBIGUOUS`, `r.fit` is `None` and evaluation raises `ValueError`. Read `r.report()` to see which checks or limits affected the search. A successful `evaluate` returns an integer, a list of integers or `None` for an unreachable score. Check the type before using the result in arithmetic or indexing it.

Use [`r.automaton`](docs/auto_dp.md#dpsearchresultautomaton) to access the
transitions of word, tree, score and FPS models. Other models return `None`.
Check the type with `isinstance` before calling model-specific methods.
FPS evaluation drops trailing zeros, so a missing coefficient within the
requested precision is zero.

For `kind="states"`, set `max_n` to the largest step you need.
If the selected method is `direct`, `evaluate` can only access the stored
prefix. A check beyond `max_n` extends that prefix to the largest checked step.

The default `strategy="auto"` combines active learning and exhaustive checks for scalar outputs in `kind="word"` and `kind="digits"`. It tests a tentative rule on all short words up to a length chosen from the alphabet size and the search budget. Each miss helps refine the rule. Both searches reuse the same answers from `naive`.

When possible, the search also fits a second rule using only the short words. If the rules disagree, it checks a shortest word that distinguishes them before trying extra probes. If both rules still match the available answers and the limits prevent a decision, the result is `AMBIGUOUS` and has no evaluator. Agreement alone does not prove correctness.

Use `strategy="active"` to refine a rule by finding counterexamples, or `strategy="exhaustive"` to fit rules on all words up to a growing length. In `auto`, `DPSearchOptions(probes=0)` disables the combined search. Use `max_cases` and `max_length` to limit calls and input lengths. A trusted `dimension_bound` can allow the search to finish early.

For linear word and digit models, extra checks combine prefixes and suffixes into a Hankel matrix. The search compares each sampled entry with the prediction and reports the observed rank as a lower bound on the required dimension. A mismatch can trigger another round of learning. These internal checks do not count towards `VALIDATED`.

If all scores are zero, the search also tries longer runs and cycles within the probe budget. A rare event can still go unseen. Include a nonzero example in `checks` and set `max_length` high enough to reach it. `probes=0` disables both extra checks.

For a fitted linear word model, `sum_choices` expands independent alternatives, `expectation` normalizes each row of weights, and `sum_subsequences` counts position subsets. Use `segment_tree` or `evaluate_runs` with linear, max-plus or min-plus word models.

For `kind="digits"`, `sum_ranges((1, K))` sums over 1 <= x < K. Use `sum_ranges((1, K), inclusive=True)` for 1 <= x <= K. With two coordinates, `sum_ranges((L, R), (A, B), inclusive=(False, True))` sums over L <= x < R and A <= y <= B.

Bounds, `evaluate` and the inputs in `checks` accept integers or strings of
digits in the model base (2 to 36). With `base=2`, `"0010"` means 2. With
`base=10`, a long decimal input can be used directly. The oracle still
receives integers. Vector digit outputs use active learning, and
`sum_ranges` adds each component separately.

### Learning several scores at once

If only a few inputs contribute to the requested total, return one component per category with `output="vector"`. Short inputs can then reveal transitions between categories. Here each integer contributes its value to the component indexed by its number of set bits, up to three.

```python
from cplib.tools.auto_dp import auto_dp


def scores(x: int) -> list[int]:
    return [x if x.bit_count() == k else 0 for k in range(4)]


r = auto_dp(scores, kind="digits", base=2, output="vector")
assert r.sum_ranges((1, 7), inclusive=True) == [0, 7, 14, 7]
```

The same fit handles every category and interval. Keep the vector small enough to fit the search budget. Use `moments=k` when the extra components are powers of a single score.

### Learning constraints on action sequences

Use `choice_scores` when the oracle takes a score table and returns the
optimal total. Here the oracle requires the same column in every row.
Use `restore=True` to recover an optimal action sequence.

```python
from cplib.tools.auto_dp import auto_dp


def naive(rows: list[list[int]]) -> int:
    return max(sum(row[a] for row in rows) for a in range(2))


rows = [[4, 1], [2, 3]]
r = auto_dp(naive, "AB", objective="max", choice_scores=(1, 2), checks=[(rows, 6)])
assert r.evaluate(rows) == 6
assert r.best_choices(rows, restore=True) == (6, ["A", "A"])
```

With `choice_scores=(1, 2)`, the learner gives the proposed action 2 points and all others 1. A legal plan of length n scores exactly 2n on its own table. For `objective="min"` it gives the proposed action 1 point instead. The legal plans must be independent of the scores and the objective must be the sum of the chosen entries. Only the tested plans are checked. Use `checks` for additional score tables.

If you already have a function scoring action sequences, omit `choice_scores`. Then `r.evaluate(plan)` scores that fixed plan and `r.best_choices(rows)` adds the local scores and optimizes over plans. Each row is a sequence in alphabet order or a mapping of available actions to scores. The compact solver from `r.generate_code(operation="best_choices")` reads the whole table as a Python literal on one line.

For variable jumps, pass `steps` to `best_choices`. Start at 0. A jump to position i uses the action and score from `rows[i - 1]`. Skipped rows contribute nothing. With `restore=True`, a reachable result is a pair of the optimal score and the actions taken. An unreachable result is always `None`.

### Compact submission code

Pass a replacement table to `generate_code` with `operation="sum_choices"`
to sum the scores of all expansions. The generated program reads one
line and runs without cplib or the expander.

```python
from cplib.tools.auto_dp import auto_dp


def naive(word: str) -> int:
    return word.count("1")


r = auto_dp(naive, "01", kind="word", dimension_bound=2)
assert r.status == "PROVEN", r.report()
assert r.sum_choices("1?", choices={"?": "01"}) == 3
source = r.generate_code(operation="sum_choices", choices={"?": "01"})
print(source, end="")
```

Use `generate_code(minimal=True)` in any mode to emit a standalone program
for `evaluate`. Simple models use a direct loop. For recurrence evaluation,
formal power series and order statistics, the generator uses this checkout's
`expander.sh` to include the required cplib math routines. The generated
program runs without cplib and uses the parameters fixed at training time.

A sum operation selects compact output automatically. Use `sum_choices` for `word`, `vector` and `moments`. Without a replacement table, supply a Python literal such as `["1", "01"]`. Scalar `word` also supports `sum_subsequences` and `sum_substrings`.

For `digits`, `r.generate_code(operation="sum_ranges", inclusive=True)` reads decimal pairs `L1 R1 L2 R2 ...` on one line, even when the model uses another base. The default is half-open. A tuple such as `inclusive=(True, False)` includes only the first upper endpoint. Vector outputs are printed on one line.

## Finding a fast DP evaluator

Give [`auto_guess`](docs/auto_dp.md#auto_guess) an iterator starting at
`dp[0]` and any known answers for the same fixed parameters. This example
counts binary strings without adjacent ones, including the empty string.

```python
from collections.abc import Iterator

from cplib.tools.auto_dp import auto_guess


def counts() -> Iterator[int]:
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

result = auto_guess_word(sum, {1, 3, 7}, max_length=4, checks=[([7] * 20, 140)])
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
from math import prod

from cplib.tools.auto_dp import auto_guess_weighted_fps


def naive(word: tuple[tuple[str, int], ...]) -> list[int]:
    return [0] * len(word) + [prod(w for _, w in word)]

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
`output="fps"` together with `weights` to require interpolation. Include
independent checks for extrapolation.

```python
from math import prod

from cplib.tools.auto_dp import auto_dp


def weighted(word: tuple[tuple[str, int], ...]) -> list[int]:
    return [0] * len(word) + [prod(w * w + 1 for _, w in word)]

r = auto_dp(weighted, "a", weights=range(10**9), output="fps")
assert r.evaluate([("a", 10)]) == [0, 101]
assert r.sum_products([("a", 2)], [(1, [2])]) == [0, 0, 25]
```

For independent choices, call `auto_guess_order_statistics(naive, choices=k)`
with default k=2. The oracle receives a list of k-tuples and returns one
sum per sorted rank. Probes use increasing positive entries within each
row and allow ties between rows. Use a prime larger than k. The solver
interpolates a common polynomial score on single rows, moves one entry
without crossing another and learns linear rank factors from output
differences. It checks full outputs on fresh rows. Finite checks cannot
prove independence or polynomiality.

```python
from itertools import product

from cplib.tools.auto_dp import auto_guess_order_statistics


def ranks(rows: list[tuple[int, ...]]) -> list[int]:
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(x * x for x in col) for col in columns]

r = auto_guess_order_statistics(ranks, choices=3)
assert r.evaluate([(1, 2, 3)]) == [14]
```

The generated rank solver reads n followed by n rows and prints one
answer per line. It retains trailing zeros. If the rank distribution
is known, call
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
score = auto_guess_max_plus(lambda w: -w.count("b"), "ab", checks=[("b" * 100, -100)])
assert score.status == "VALIDATED"
series = auto_guess_fps(lambda w: [1, len(w)], "a")
assert series.evaluate("aaa") == [1, 3]
```

For graph inputs, `auto_dp` and `auto_guess_tree` accept the same
`tree_format` for the oracle, checks, evaluation and generated solver.
The oracle receives a fresh list with vertices numbered in preorder
from root 0. Renumbering vertices while preserving labels and child
order must preserve each score. With `output="per_element"`, the scores
move with their vertices, so the result uses the original vertex numbers.
For an n-vertex tree, `max_nodes` counts the n-1 edges.

| Format | Three-vertex path | Child order |
| --- | --- | --- |
| `"adjacency"` | `[[1], [0, 2], [1]]` | Neighbour order, skipping the parent |
| `"edges"` | `[(0, 1), (1, 2)]` | Input order of undirected edges |
| `"parent"` | `[-1, 0, 1]` | Increasing vertex number |

```python
from cplib.tools.auto_dp import auto_dp


def root_degree(graph: list[list[int]]) -> int:
    return len(graph[0])


r = auto_dp(root_degree, tree_format="adjacency",
            checks=[([list(range(1, 21))] + [[0]] * 20, 20)])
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

def total(edges: list[tuple[int, int, int]], labels: tuple[int, ...]) -> int:
    return sum(labels) + sum(w for _, _, w in edges)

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

### Results and replay

`run_tester()` and `Tester.run()` still return a boolean. For structured results use `run_report()`. A missing answer and missing `is_valid` give UNCHECKED, which passes without certifying correctness. Helper exceptions during a case produce a separate error verdict. For streaming, use `retain="none"` with `on_case`.

```python
from cplib.tools.tester import Result, Tester

tester = Tester(solution="other.py", python_executable="pypy3",
                random_seed=42, independent_case_seeds=True,
                log_format="both", log_scope="failures")
report = tester.run_report(retain="failures")
for case in report.failures:
    print(case.case_id, case.verdict, case.stage, case.diagnostic)
    if case.verdict is Result.WA and case.input_data is not None:
        replay = tester.run_input(case.input_data, expected_output=case.expected_output)
        regenerated = tester.run_case(case.case_id, case_seed=case.case_seed)
```

Independent seeds reset Python's global `random` before generation or judge construction. They cannot restore mutable module state, other random sources or solver behavior. For shrinking, require `validate_input(candidate) is True`, then call `run_reference(candidate)` and `run_input()`. A missing validator returns `None`. Helper failures in standalone checks raise `TesterError`.

JSON logs use a fresh directory per run under `log_dir`. Read `summary.json` and the saved `case_*.json` files from `report.json_dir`. Version 1 uses seconds, bytes and `null` for missing measurements. Text logs update matching case files only. Use `log_scope="none"` to disable files.

### Output comparison

With an expected output, `comparison="auto"` uses `judge.is_accepted` or exact equality. Explicit choices are `exact`, `tokens`, `numeric`, `unordered_tokens` and `unordered_lines`. Unordered modes preserve duplicates. Numeric comparison requires equal token counts and finite values satisfying `abs(x-y) <= max(abs_tol, rel_tol * abs(y))` for expected value `y`.

When several optimal answers are possible, check feasibility and the objective. This checker accepts any index of a maximum element.

```python
def is_accepted(inp: str, out: str, exp: str) -> bool:
    values = list(map(int, inp.split()))
    try:
        index = int(out)
    except ValueError:
        return False
    return 0 <= index < len(values) and values[index] == values[int(exp)]
```

### Interactive judging and timing

An interactive judge can expose `query_count`, `query_limit` and `final_answer`. Count only queries in `next_input`. Exceeding the limit gives QLE. Set `protocol_error` to a message to explain a protocol WA. Unmeasured counts are excluded from query statistics.

```sh
python -m cplib.tools.tester --interactive --solution other.py --timeout 5 --judge-timeout 1 --log-format json
```

Use [benchmark](docs/benchmark.md#benchmark) for sequential timing on fixed files. It includes interpreter startup and discards output. Successful trials are UNCHECKED. Peak RSS is reported where per-process measurements are available.

```python
from cplib.tools.benchmark import BenchmarkTarget, benchmark

targets = [BenchmarkTarget(), BenchmarkTarget("other.py", "pypy3")]
for result in benchmark(targets, ["cases/a.in"], repeat=3, timeout=2):
    print(result.target, result.median, result.peak_rss_bytes)
```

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
| [`DPSearchResult`](docs/auto_dp.md#dpsearchresult) | class | Selected fit, search history and measurements from a single search. |
| [`auto_guess_order_statistics`](docs/auto_dp.md#auto_guess_order_statistics) | function | Learn sums by sorted rank for independent choices from each row. |
| [`auto_dp`](docs/auto_dp.md#auto_dp) | function | Search for a DP evaluator under a soft time budget, caching oracle answers. |
| [`auto_sequence`](docs/auto_dp.md#auto_sequence) | function | Learn a zero-based sequence from a function or an iterable. |
| [`FrequencyFit`](docs/auto_dp.md#frequencyfit) | class | A size polynomial and an additive polynomial of positive frequencies. |
| [`MultisetTracker`](docs/auto_dp.md#multisettracker) | class | Maintain the fitted value under single insertions and deletions. |
| [`RangeResult`](docs/auto_dp.md#rangeresult) | class | Search result for static queries, point updates or multiset changes. |
| [`RangeTree`](docs/auto_dp.md#rangetree) | class | Point assignments, swaps and half-open queries for a selected model. |
| [`auto_range`](docs/auto_dp.md#auto_range) | function | Learn an interval model from a deterministic small solver. |

### [`auto_greedy.py`](docs/auto_greedy.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`GreedyPriority`](docs/auto_greedy.md#greedypriority) | class | A candidate priority shared by all decisions in a simulation. |
| [`GreedyResult`](docs/auto_greedy.md#greedyresult) | class | Surviving rules and the first counterexample for each rejected rule. |
| [`auto_greedy`](docs/auto_greedy.md#auto_greedy) | function | Search stable orders, repeated greedy choices and named candidate solvers. |

### [`auto_qubo.py`](docs/auto_qubo.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BinaryOptimizationResult`](docs/auto_qubo.md#binaryoptimizationresult) | class | Optimal score and original bits, or FAILED when no enabled solver applies. |
| [`auto_qubo`](docs/auto_qubo.md#auto_qubo) | function | Optimize additive integer scores on n bits with optional fixed values. |

### [`benchmark.py`](docs/benchmark.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BenchmarkTarget`](docs/benchmark.md#benchmarktarget) | class | One solution and interpreter pair. |
| [`Measurement`](docs/benchmark.md#measurement) | class | One trial. |
| [`BenchmarkReport`](docs/benchmark.md#benchmarkreport) | class | Measurements and successful-trial statistics in seconds and bytes. |
| [`benchmark`](docs/benchmark.md#benchmark) | function | Run targets sequentially on the same unmodified files. |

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
| [`MainRun`](docs/tester.md#mainrun) | class | Result of one solution subprocess execution. |
| [`CaseResult`](docs/tester.md#caseresult) | class | One case with its verdict, captured text and optional measurements. |
| [`RunReport`](docs/tester.md#runreport) | class | Aggregate statistics and retained cases, in execution order. |
| [`TesterError`](docs/tester.md#testererror) | class | A failed helper call with its verdict, stage and timeout flag. |
| [`Tester`](docs/tester.md#tester) | class | Run generated, fixed, or interactive local testcases. |
| [`run_tester`](docs/tester.md#run_tester) | function | Run `Tester` with keyword arguments. |
| [`record_cases`](docs/tester.md#record_cases) | function | Generate fixed input/output files for ``cases`` mode. |

### [`type.py`](docs/type.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Comparable`](docs/type.md#comparable) | class | Protocol for types that define a strict weak ordering. |

<!-- END GENERATED API -->
