<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.auto_greedy

[English](auto_greedy.md)

[パッケージガイド](../README.ja.md) · [ソース](../auto_greedy.py)

[`GreedyPriority`](#greedypriority) · [`GreedyResult`](#greedyresult) · [`auto_greedy`](#auto_greedy)

## `GreedyPriority`

[メソッド](#greedypriority-メソッド) · [ソース](../auto_greedy.py#L18)

シミュレーション中のすべての選択で使う優先規則の候補です。

既定ではキーが最小の候補、reverse=True なら最大の候補を選びます。同点なら先に現れた候補を優先します。

```python
GreedyPriority(key: Callable[[_T], Any], reverse: bool = False)
```

**空間計算量** — キー関数を除いて O(1)。

### `GreedyPriority` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`choose`](#greedyprioritychoose) | 現在の状態で優先度を計算し直して一手を選びます。 | 候補数 k に対してキーの計算は O(k) 回。 |
| [`queue`](#greedypriorityqueue) | 挿入時にキーを計算して保持し、同点なら挿入順に取り出す優先度付きキューを作ります。 | 初期要素数 n に対してキーの計算と比較は O(n) 回。 |

### `GreedyPriority.choose`

[GreedyPriority のメソッド](#greedypriority-メソッド) · [ソース](../auto_greedy.py#L37)

```python
choose(actions: Iterable[_A], *, features: Callable[[_A], _T] | None = None) -> _A
```

現在の状態で優先度を計算し直して一手を選びます。

既定では候補と学習時の要素が同じ形式であると仮定します。形式が異なる場合は features で各候補を学習時の形式に変換してください。候補が空の場合は ValueError を送出します。

**時間計算量** — 候補数 k に対してキーの計算は O(k) 回。

### `GreedyPriority.queue`

[GreedyPriority のメソッド](#greedypriority-メソッド) · [ソース](../auto_greedy.py#L52)

```python
queue(items: Iterable[_T] = ()) -> KeyedPriorityQueue[_T]
```

挿入時にキーを計算して保持し、同点なら挿入順に取り出す優先度付きキューを作ります。

**時間計算量** — 初期要素数 n に対してキーの計算と比較は O(n) 回。

## `GreedyResult`

[メソッド](#greedyresult-メソッド) · [ソース](../auto_greedy.py#L62)

残った選択規則と、除外した各規則の最初の反例。

自動生成した規則が一つに絞れた場合、その優先規則を再利用できます。ユーザー指定の規則が残った場合や解法が決まらなかった場合、priority は None です。

```python
GreedyResult(
    status: SearchStatus,
    candidates: tuple[str, ...],
    counterexamples: dict[str, tuple[_T, ...]],
    fit: _Rule[_T] | None,
    tested: int,
    elapsed: float,
    oracle_calls: int,
    timed_out: bool,
    history: tuple[str, ...],
    priority: GreedyPriority[_T] | None = None,
)
```

**空間計算量** — 規則数 k、反例の最大長 m に対して O(k m)。

### `GreedyResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`method`](#greedyresultmethod) | 規則が一つだけ残ったとき、その規則を返します。 |
| [`report`](#greedyresultreport) | 検算結果と別途必要な証明を示します。 |
| [`validate`](#greedyresultvalidate) | 探索を再開せずに新しい入力で検算します。 |
| [`evaluate`](#greedyresultevaluate) | 一つに絞れた規則を適用します。 |

### `GreedyResult.method`

[GreedyResult のメソッド](#greedyresult-メソッド) · [ソース](../auto_greedy.py#L84)

```python
method: str | None
```

規則が一つだけ残ったとき、その規則を返します。

### `GreedyResult.report`

[GreedyResult のメソッド](#greedyresult-メソッド) · [ソース](../auto_greedy.py#L88)

```python
report() -> str
```

検算結果と別途必要な証明を示します。

### `GreedyResult.validate`

[GreedyResult のメソッド](#greedyresult-メソッド) · [ソース](../auto_greedy.py#L94)

```python
validate(checks: Iterable[tuple[Sequence[_T], int]]) -> bool
```

探索を再開せずに新しい入力で検算します。

### `GreedyResult.evaluate`

[GreedyResult のメソッド](#greedyresult-メソッド) · [ソース](../auto_greedy.py#L100)

```python
evaluate(items: Sequence[_T]) -> int
```

一つに絞れた規則を適用します。候補が複数またはゼロの場合は ValueError が発生します。

## `auto_greedy`

[ソース](../auto_greedy.py#L119)

安定ソートの順序、繰り返し選択する際の優先規則、名前付きの候補解法を探索します。

小さな入力に対する厳密解と、score、simulate、rules のうち一つ以上を渡します。score では要素を一度並べ替えます。simulate(items, priority) では選べる手、状態の更新、終了条件を指定します。毎回選び直すには priority.choose、候補を追加したり取り出したりするには priority.queue を使います。どの規則でもシミュレーションが終了するようにしてください。

どちらの方式も各キーについて優先する向きを両方試します。既定のキーは整数そのもの、または整数タプルの各成分と 2 成分の和・差です。学習とは別の検算例があれば VALIDATED になり得ます。正当性の証明は別途必要です。

```python
auto_greedy(
    naive: _Rule[_T],
    cases: Iterable[Sequence[_T]],
    *,
    score: _Rule[_T] | None = None,
    simulate: Callable[[Sequence[_T], GreedyPriority[_T]], int] | None = None,
    keys: Mapping[str, Callable[[_T], Any]] | None = None,
    rules: Mapping[str, _Rule[_T]] | None = None,
    checks: Iterable[tuple[Sequence[_T], int]] = (),
    max_cases: int = 512,
    max_size: int = 7,
    time_limit: float = 10.0,
    verbose: bool = False,
) -> GreedyResult[_T]
```

**時間計算量**

厳密解の呼び出しは高々 max_cases 回です。各ケースで残った各規則を 1 回評価します。並べ替えの比較回数は O(n log(n+1)) です。シミュレーションの計算量はコールバックによります。

**使用例**

```python
from cplib.tools.auto_greedy import auto_greedy

r = auto_greedy(min, [(2, 1), (1, 2)], score=lambda a: a[0])
r.method, r.evaluate([8, 5, 9])  # => ('value asc', 5)
def merge(items, priority):
    q = priority.queue(items)
    cost = 0
    while len(q) > 1:
        size = q.pop() + q.pop()
        cost += size
        q.push(size)
    return cost
r = auto_greedy(lambda a: 2*sum(a)-max(a), [(1, 2, 4)], simulate=merge)
r.method, r.evaluate([1, 2, 4, 8])  # => ('value min', 25)
```
