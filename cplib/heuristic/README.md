# cplib.heuristic

[日本語](README.ja.md)

`cplib.heuristic` contains utilities for heuristic and optimization problems.

See the [API reference](#api-reference) for signatures, examples and operation costs.

## Choosing a search strategy

- Use [`BeamSearch`](docs/beam_search.md#beamsearch) when you construct
  solutions in stages. At each depth the beam retains a bounded number
  of candidates. A larger width costs more evaluations and memory.
- Use [`SimulatedAnnealing`](docs/simulated_annealing.md#simulatedannealing)
  when you can modify a complete solution. The temperature schedule
  controls how often the solver accepts a worse score.
- For incremental scoring, implement [`Move`](docs/neighborhood.md#move).
  [`Annealer`](docs/simulated_annealing.md#annealer) and
  [`HillClimbing`](docs/simulated_annealing.md#hillclimbing) share the same
  `run_moves` interface.

## Submission templates

The [annealing template](../../test/local/heuristic/templates/annealing.py) and
[beam search template](../../test/local/heuristic/templates/beam.py) both read
a binary string and try to match it. Copy one file, replace the input, state,
scoring and moves, then set the time budget. Run `./expander.sh main.py submission.py`
from the repository root to create a standalone file.

See [AHC001](../../test/local/heuristic/ahc001/main.py) for reversible moves,
[AHC002](../../test/local/heuristic/ahc002/main.py) for path reconstruction
and [AHC006](../../test/local/heuristic/ahc006/main.py) for combining two
neighborhoods to minimize route length.
For local comparisons, pass `--input-dir` to the comparison or tuning script
with the directory containing `0000.txt`, `0001.txt` and so on.
Each worker reads the file selected by its case seed as a string.

## Quick start

Build a binary string one character at a time. Score each prefix by the
number of positions that already match the target. Higher scores win by
default, so at depth three the best candidate matches all three positions.

```python
from cplib.heuristic import BeamSearch

target = "101"
solver = BeamSearch(
    expand=lambda prefix: (prefix + "0", prefix + "1"),
    evaluate=lambda prefix: float(sum(a == b for a, b in zip(prefix, target))),
    beam_width=2,
)
result = solver.search(initial_states=[""], max_depth=len(target), return_last=True)
assert result.best_state == target
assert result.best_score == 3.0
```

By default the best score may come from a shorter prefix. Use `return_last=True`
for the deepest nonempty layer and check `depth_reached` for a required length.
Set `keep_frontier=True` to reuse the final candidates in local search.
The [color sequence example](../../test/local/heuristic/beam_search/main.py)
shares prefixes with [`Trace`](docs/beam_search.md#trace).

With `state_key`, the default keeps the first occurrence per layer. Use
`dedup="best"` if the same future choices and goal status can be reached with
different scores. [`ZobristHash`](docs/zobrist.md#zobristhash) updates a board
key in constant time per changed cell. Hash collisions can discard a candidate.

## Allocating a beam

Pass a function such as `beam_width=lambda depth: 8 if depth < 3 else 32`
to set the width of each layer, starting at depth zero. With a finite timer,
[`AdaptiveBeamWidth`](docs/beam_search.md#adaptivebeamwidth) uses the cost per
parent in the previous layer to divide the remaining time among layers.
It keeps up to `max_width` candidates and limits how many it expands.
Allow time for the last layer, path reconstruction and output.

Use `group_key` and `group_limit` to cap similar candidates after deduplication.
For example, keep at most two paths ending at the same position. This can
leave slots empty. Goals are checked before applying the cap.

```python
from cplib.heuristic import AdaptiveBeamWidth, BeamSearch, TimeManager

walk = BeamSearch(
    expand=lambda path: (path + (path[-1] + step,) for step in (-1, 1)),
    evaluate=lambda path: len(set(path)),
    beam_width=AdaptiveBeamWidth(32, reserve=0.01),
    group_key=lambda path: path[-1], group_limit=2,
)
result = walk.search([(0,)], 20, timer=TimeManager(0.5), return_last=True)
assert len(result.best_state) == result.depth_reached + 1
```

When copying a board is expensive, use
[`IncrementalBeamSearch`](docs/incremental_beam_search.md#incrementalbeamsearch).
It restores the input board and returns a sequence of replayable moves.
Set `precomputed_delta=True` if the delta is known before applying the move.
The solver can then skip trial moves when no key or goal needs the child board.
The [grid walk example](../../test/local/heuristic/grid_beam/benchmark.py)
implements both approaches.

[`ChokudaiSearch`](docs/chokudai_search.md#chokudaisearch) keeps a queue at
each depth. Later sweeps can expand alternatives skipped on the first sweep.
Set `passes` or a finite timer. The solver checks time before each parent
and returns the best goal across sweeps. Without a goal, it defaults to
the deepest layer. Use `return_last=False` to compare all depths.

## Reversible moves

Maximize the number of ones by flipping one bit per move. The delta is
the new score minus the previous score, including for minimization.

```python
from dataclasses import dataclass
from cplib.heuristic import Annealer, Neighborhood, XorShift

@dataclass(slots=True)
class Flip:
    index: int
    delta: int

    def apply(self, state):
        state[self.index] ^= 1

    def revert(self, state):
        state[self.index] ^= 1

    def score_delta(self):
        return self.delta

def propose(state, rng):
    i = rng.randrange(len(state))
    return Flip(i, 1 - 2 * state[i])

current = Neighborhood([0] * 10, 0)
solver = Annealer(2.0, 0.01, rng=XorShift(0))
result = solver.run_moves(current, propose, iterations=500, copy_state=list.copy)
assert result.best_score == sum(result.best_state)
assert current.score == sum(current.state)
```

The solver changes `current` in place. It copies the initial solution and
each new best solution. For nested lists, copy the rows that a move may
change. See the [weighted Max-Cut example](../../test/local/heuristic/simulated_annealing/main.py)
for moves that affect several vertices.

## From a beam to local search

[`hybrid_search`](docs/hybrid_search.md#hybrid_search) runs a constructor and
then calls `run_moves` on an `Annealer` or `HillClimbing`. In this example,
the beam assigns the first four bits. Fill the rest with zeros, score the
complete solution and reuse `propose` from the previous example.

```python
from cplib.heuristic import BeamSearch, hybrid_search

def construct(phase):
    beam = BeamSearch(lambda p: (p + [0], p + [1]), sum, beam_width=2)
    prefix = beam.search([[]], 4, timer=phase, return_last=True).best_state
    bits = prefix + [0] * (10 - len(prefix))
    return Neighborhood(bits, sum(bits))

refined = hybrid_search(
    construct, Annealer(2.0, 0.01, rng=XorShift(42)), propose,
    iterations=500, copy_state=list.copy,
)
assert refined.best_score == sum(refined.best_state) >= 4
```

With a finite timer, `construction_ratio` defaults to 0.3 of the remaining
time after subtracting `reserve` seconds. Cooling starts at progress zero
and uses the time left by construction. Always return a feasible solution
from the constructor, even if its timer has expired. The iteration limit
and statistics cover local moves only.

The [Max-Cut benchmark](../../test/local/heuristic/simulated_annealing/benchmark.py)
accepts keyword arguments such as `beam_width` and `start_temp`.
Use [tune_heuristic.py](../../scripts/tune_heuristic.py) with a
[JSON grid](../../test/local/heuristic/simulated_annealing/hybrid.json)
to rank settings by mean score. Only settings that succeed on every input
qualify. Use `--validation-cases` for a separate comparison on new inputs.
Pass the resulting `best.json` to
[compare_heuristic.py](../../scripts/compare_heuristic.py) with `--candidate-params`.

## Multiple neighborhoods and restarts

The following example uses `Flip` and `propose` from the previous example.
Mix random flips with a move that picks the first zero when possible.
[`NeighborhoodSelector`](docs/search.md#neighborhoodselector) samples the
two generators with relative weights 4 and 1. Set `adapt_interval=256` to
favor moves with a higher improvement rate in the preceding 256 attempts.
Fixed weights are the default.

```python
from cplib.heuristic import MultiStart, NeighborhoodSelector, SearchStats

def first_zero(state, rng):
    if 0 in state:
        return Flip(state.index(0), 1)
    return propose(state, rng)

stats = SearchStats()

def search(seed, iterations, timer):
    rng = XorShift(seed)
    bits = [rng.randrange(2) for _ in range(10)]
    moves = NeighborhoodSelector({"random": (4, propose), "first": (1, first_zero)})
    return Annealer(2.0, 0.01, rng=rng).run_moves(
        Neighborhood(bits, sum(bits)), moves, iterations,
        timer=timer, copy_state=list.copy, stats=stats,
    )

best = MultiStart(4, seed=42).run(search, iterations=1000)
assert best is not None and best.best_score == sum(best.best_state)
assert best.iterations == stats.total.attempts == 1000
assert sum(s.attempts for s in stats.by_name.values()) == 1000
```

[`MultiStart`](docs/multi_start.md#multistart) divides the total budget across
starts. Use the same optimization direction for the inner and outer solvers.
With a deadline, check for `None` if no start could run.
[`SearchStats`](docs/search.md#searchstats) counts all attempts, accepted
losses and strict improvements. A recovery after a loss can improve the
current state without setting a new best. Omit `stats` to skip counting.

## Time budgets

Fix the seed and iteration count for reproducible comparisons. Both `run`
and `run_moves` also accept `timer=TimeManager(1.9)`. A finite timer
determines progress and an optional iteration limit caps attempts.
With `check_interval=64` the solver reads the clock once per 64 moves.
Leave time for the last batch and output. Beam search checks between layers.

In a custom loop, save the score before trying a move. Reuse the timer
to continue cooling across batches. The following loop uses the objects above.

```python
from cplib.heuristic import TimeManager

timer = TimeManager(0.02)
while (progress := timer.progress()) < 1:
    move = propose(current.state, solver.rng)
    previous = current.score
    delta = current.apply_delta(move)
    if not solver.accept(delta, progress):
        current.revert(move, previous_score=previous)
```

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package heuristic
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`beam_search.py`](docs/beam_search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Trace`](docs/beam_search.md#trace) | class | Link an action to a shared prefix for iterative path reconstruction. |
| [`AdaptiveBeamWidth`](docs/beam_search.md#adaptivebeamwidth) | class | Budget the remaining time equally across the remaining expansion layers. |
| [`BeamSearchResult`](docs/beam_search.md#beamsearchresult) | class | Summary of a beam search run. |
| [`BeamSearch`](docs/beam_search.md#beamsearch) | class | Reusable beam search solver. |

### [`chokudai_search.py`](docs/chokudai_search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ChokudaiSearch`](docs/chokudai_search.md#chokudaisearch) | class | Revisit promising alternatives with a priority queue at each depth. |

### [`hybrid_search.py`](docs/hybrid_search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`hybrid_search`](docs/hybrid_search.md#hybrid_search) | function | Build a complete solution, then improve it with reversible moves. |

### [`incremental_beam_search.py`](docs/incremental_beam_search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`IncrementalBeamResult`](docs/incremental_beam_search.md#incrementalbeamresult) | class | A selected path that can be replayed on the original board. |
| [`IncrementalBeamSearch`](docs/incremental_beam_search.md#incrementalbeamsearch) | class | Explore a beam by applying and undoing moves on one board. |

### [`multi_start.py`](docs/multi_start.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`MultiStartResult`](docs/multi_start.md#multistartresult) | class | Best solution and totals from completed starts. |
| [`MultiStart`](docs/multi_start.md#multistart) | class | Split a total budget among independent local searches. |

### [`neighborhood.py`](docs/neighborhood.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Move`](docs/neighborhood.md#move) | class | Protocol for a reversible local-search move. |
| [`Neighborhood`](docs/neighborhood.md#neighborhood) | class | Pair a mutable state with its current score. |

### [`random.py`](docs/random.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SplitMix64`](docs/random.md#splitmix64) | class | 64-bit SplitMix64 pseudo-random number generator. |
| [`XorShift`](docs/random.md#xorshift) | class | xorshift128+ pseudo-random number generator. |
| [`XorShift32`](docs/random.md#xorshift32) | class | Marsaglia xorshift32 with a period of 2**32 - 1. |

### [`search.py`](docs/search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`MoveStats`](docs/search.md#movestats) | class | Counts for one move type or an entire search. |
| [`SearchStats`](docs/search.md#searchstats) | class | Accumulate optional counters across local search runs. |
| [`NeighborhoodSelector`](docs/search.md#neighborhoodselector) | class | Choose a named move generator by weight for run_moves. |

### [`simulated_annealing.py`](docs/simulated_annealing.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`AnnealingSchedule`](docs/simulated_annealing.md#annealingschedule) | class | Cooling schedule for simulated annealing. |
| [`AnnealingResult`](docs/simulated_annealing.md#annealingresult) | class | Result of a simulated annealing run. |
| [`Annealer`](docs/simulated_annealing.md#annealer) | class | Accept or reject individual moves in a custom annealing loop. |
| [`HillClimbing`](docs/simulated_annealing.md#hillclimbing) | class | Improve a solution with reversible moves, optionally allowing ties. |
| [`SimulatedAnnealing`](docs/simulated_annealing.md#simulatedannealing) | class | Reusable simulated annealing solver. |

### [`time_manager.py`](docs/time_manager.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TimeManager`](docs/time_manager.md#timemanager) | class | Track elapsed time against a fixed timeout. |

### [`zobrist.py`](docs/zobrist.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ZobristHash`](docs/zobrist.md#zobristhash) | class | Maintain a 64-bit board hash under single-cell changes. |

<!-- END GENERATED API -->
