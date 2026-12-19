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
- For a custom loop with reversible changes, implement
  [`Move`](docs/neighborhood.md#move) and maintain the score with
  [`Neighborhood`](docs/neighborhood.md#neighborhood).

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
result = solver.search(initial_states=[""], max_depth=len(target))
assert result.best_state == target
assert result.best_score == 3.0
```

For reproducible comparisons, fix the [random seed](docs/random.md) and
iteration count. For a wall-clock budget, check
[`TimeManager.remaining`](docs/time_manager.md#timemanagerremaining)
between batches. Leave time for the final batch and output.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package heuristic
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`beam_search.py`](docs/beam_search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BeamSearchResult`](docs/beam_search.md#beamsearchresult) | class | Summary of a beam search run. |
| [`BeamSearch`](docs/beam_search.md#beamsearch) | class | Reusable beam search solver. |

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

### [`simulated_annealing.py`](docs/simulated_annealing.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`AnnealingSchedule`](docs/simulated_annealing.md#annealingschedule) | class | Cooling schedule for simulated annealing. |
| [`AnnealingResult`](docs/simulated_annealing.md#annealingresult) | class | Result of a simulated annealing run. |
| [`SimulatedAnnealing`](docs/simulated_annealing.md#simulatedannealing) | class | Reusable simulated annealing solver. |

### [`time_manager.py`](docs/time_manager.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TimeManager`](docs/time_manager.md#timemanager) | class | Track elapsed time against a fixed timeout. |

<!-- END GENERATED API -->
