<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.cover

[English](cover.md)

[パッケージガイド](../README.ja.md) · [ソース](../cover.py)

[`ExactCover`](#exactcover) · [`SetCoverResult`](#setcoverresult) · [`WeightedSetCover`](#weightedsetcover)

## `ExactCover`

[メソッド](#exactcover-メソッド) · [ソース](../cover.py#L8)

主列をちょうど 1 回ずつ、副列を高々 1 回ずつ覆います。

主列の番号は 0 から primary-1 で、その後に副列が続きます。解は選んだ順に行 ID を並べたものです。ID は 0 始まりで、同じ内容の行にも別々の ID が付きます。副列だけを含む行は選ばなくても構いません。

```python
ExactCover(primary: int, secondary: int = 0)
```

**空間計算量** — 列数を n、行数を m として O(n*m) ビット。これに探索スタックの領域が加わります。

**使用例**

```python
from cplib.optimization import ExactCover

cover = ExactCover(2, secondary=1)
[cover.add_row(row) for row in ([0, 2], [1, 2], [0, 1])]  # => [0, 1, 2]
cover.solve()  # => [2]
cover.count()  # Rows 0 and 1 cannot share the secondary column.  => 1
```

### `ExactCover` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_row`](#exactcoveradd_row) | 列番号の集合を 1 行として追加し、その行 ID を返します。 | — |
| [`solutions`](#exactcoversolutions) | まだ覆われていない列のうち候補行が最も少ない列を優先し、すべての被覆を順次列挙します。 | 最悪時は指数時間です。探索木の各ノードで O(n) 回のビット集合演算を行います。 |
| [`solve`](#exactcoversolve) | 被覆を 1 つ返します。存在しなければ None を返します。 | — |
| [`count`](#exactcovercount) | 解を保存せずに被覆の総数を数えます。 | — |

### `ExactCover.add_row`

[ExactCover のメソッド](#exactcover-メソッド) · [ソース](../cover.py#L35)

```python
add_row(columns: Iterable[int]) -> int
```

列番号の集合を 1 行として追加し、その行 ID を返します。

### `ExactCover.solutions`

[ExactCover のメソッド](#exactcover-メソッド) · [ソース](../cover.py#L50)

```python
solutions() -> Iterator[list[int]]
```

まだ覆われていない列のうち候補行が最も少ない列を優先し、すべての被覆を順次列挙します。

**時間計算量** — 最悪時は指数時間です。探索木の各ノードで O(n) 回のビット集合演算を行います。

**空間計算量** — 深さ d のスタックに O(d*(n+m)) ビット。これに加えてモデルのスナップショットを保持します。

### `ExactCover.solve`

[ExactCover のメソッド](#exactcover-メソッド) · [ソース](../cover.py#L100)

```python
solve() -> list[int] | None
```

被覆を 1 つ返します。存在しなければ None を返します。

### `ExactCover.count`

[ExactCover のメソッド](#exactcover-メソッド) · [ソース](../cover.py#L104)

```python
count() -> int
```

解を保存せずに被覆の総数を数えます。

## `SetCoverResult`

[ソース](../cover.py#L109)

最小の合計コストと、選んだ集合の ID を追加順に並べた列。

```python
SetCoverResult(cost: int, selected: list[int])
```

**空間計算量** — 集合数を m として O(m)。

**使用例**

```python
from cplib.optimization import WeightedSetCover

cover = WeightedSetCover(2)
cover.add_set([0, 1], cost=5)  # => 0
result = cover.solve()
result.cost, result.selected  # => (5, [0])
```

## `WeightedSetCover`

[メソッド](#weightedsetcover-メソッド) · [ソース](../cover.py#L127)

各要素を少なくとも 1 回覆うように集合を選び、整数コストの合計を最小化します。

要素の ID は 0 から n-1 です。集合どうしは重なっても構いません。各集合は高々 1 回選べます。コストが負の集合は、空集合であっても選ぶと必ず合計コストが下がります。

```python
WeightedSetCover(n: int)
```

**空間計算量** — m 個の集合について、マスクとコストをそれぞれ O(m) 個保持します。各マスクは最大 n ビットです。

**使用例**

```python
from cplib.optimization import WeightedSetCover

cover = WeightedSetCover(3)
cover.add_set([0, 1], 4)  # => 0
cover.add_set([1, 2], 3)  # => 1
cover.add_set([0, 1, 2], 10)  # => 2
cover.solve()  # => SetCoverResult(cost=7, selected=[0, 1])
```

### `WeightedSetCover` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_set`](#weightedsetcoveradd_set) | 集合を追加し、追加順に 0 から割り当てた ID を返します。 | — |
| [`solve`](#weightedsetcoversolve) | 最適な被覆を 1 つ返します。覆えない要素がある場合は None を返します。 | 要素数を n、集合数を m として O((m+1) * 2^n) 回の整数演算。 |

### `WeightedSetCover.add_set`

[WeightedSetCover のメソッド](#weightedsetcover-メソッド) · [ソース](../cover.py#L154)

```python
add_set(elements: Iterable[int], cost: int = 1) -> int
```

集合を追加し、追加順に 0 から割り当てた ID を返します。重複する要素は 1 回だけ数えます。

### `WeightedSetCover.solve`

[WeightedSetCover のメソッド](#weightedsetcover-メソッド) · [ソース](../cover.py#L165)

```python
solve() -> SetCoverResult | None
```

最適な被覆を 1 つ返します。覆えない要素がある場合は None を返します。

**時間計算量** — 要素数を n、集合数を m として O((m+1) * 2^n) 回の整数演算。

**空間計算量** — 解の復元用の領域を含めて O(2^n + m) 個の要素を保持します。
