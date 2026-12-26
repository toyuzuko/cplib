<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.matching

[English](matching.md)

[パッケージガイド](../README.ja.md) · [ソース](../matching.py)

[`MatchingSuccess`](#matchingsuccess) · [`MatchingFailure`](#matchingfailure) · [`MaximumMatching`](#maximummatching) · [`MaximumWeightMatching`](#maximumweightmatching) · [`MinimumWeightPerfectMatching`](#minimumweightperfectmatching) · [`BipartiteMaximumMatching`](#bipartitemaximummatching) · [`linear_sum_assignment`](#linear_sum_assignment) · [`BipartiteMinimumWeightMaximumMatching`](#bipartiteminimumweightmaximummatching) · [`EdgeCoverResult`](#edgecoverresult) · [`minimum_weight_bipartite_edge_cover`](#minimum_weight_bipartite_edge_cover) · [`BipartiteMaximumWeightMatching`](#bipartitemaximumweightmatching)

## `MatchingSuccess`

[メソッド](#matchingsuccess-メソッド) · [ソース](../matching.py#L11) · [Library Checker · general_weighted_matching](../../../test/library_checker/general_weighted_matching.test.py)

マッチングに成功したときの結果。

```python
MatchingSuccess(weight: int, edges: list[tuple[int, int]], success: Literal[True])
```

| 属性 | 説明 |
| --- | --- |
| `weight` | マッチングに含まれる辺の重みの合計。 |
| `edges` | マッチした頂点の組。一般グラフの場合は元の頂点番号で ``u < v`` となる組を返します。二部グラフの場合は左右それぞれの頂点番号で ``(left_vertex, right_vertex)`` を返します。 |
| `success` | 常に ``True``。 |

指定したマッチングが存在するときの結果です。成功・失敗は ``result.success`` で判定します。空のマッチングが解の場合、長さが 0 なので結果自体を真偽値として評価すると偽になります。マッチした辺は元の頂点番号で表します。

**空間計算量** — O(k)。k はマッチした辺の数です。

**使用例**

```python
from cplib.graph import MaximumWeightMatching

solver = MaximumWeightMatching(2)
solver.add_edge(0, 1, 5)
result = solver.solve()
result.success, result.weight, result.edges  # => (True, 5, [(0, 1)])
```

### `MatchingSuccess` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`__len__`](#matchingsuccess__len__) | マッチした辺の数を返します。 | O(1) |

### `MatchingSuccess.__len__`

[MatchingSuccess のメソッド](#matchingsuccess-メソッド) · [ソース](../matching.py#L41)

```python
__len__() -> int
```

マッチした辺の数を返します。

**戻り値** — マッチした辺の数。

**時間計算量** — O(1)

## `MatchingFailure`

[メソッド](#matchingfailure-メソッド) · [ソース](../matching.py#L54)

マッチングに失敗したときの結果。

```python
MatchingFailure(weight: None, edges: None, success: Literal[False])
```

| 属性 | 説明 |
| --- | --- |
| `weight` | 常に ``None``。 |
| `edges` | 常に ``None``。 |
| `success` | 常に ``False``。 |

指定したマッチングが存在しないときの結果です。通常のマッチング API では真偽値として評価すると偽になり、辺の情報はありません。

**空間計算量** — O(1)

**使用例**

```python
from cplib.graph import MinimumWeightPerfectMatching

result = MinimumWeightPerfectMatching(2).solve()
result.success, result.edges  # => (False, None)
```

### `MatchingFailure` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`__len__`](#matchingfailure__len__) | マッチした辺の数を返します。 | O(1) |

### `MatchingFailure.__len__`

[MatchingFailure のメソッド](#matchingfailure-メソッド) · [ソース](../matching.py#L79)

```python
__len__() -> int
```

マッチした辺の数を返します。

**戻り値** — 常に ``0``。

**時間計算量** — O(1)

## `MaximumMatching`

[メソッド](#maximummatching-メソッド) · [ソース](../matching.py#L95) · [Library Checker · general_matching](../../../test/library_checker/general_matching.test.py)

一般無向グラフの最大マッチングを求めます。

貪欲法で初期マッチングを作り、Edmonds の Blossom 法で増加路を探します。隣接リストと頂点数に比例する作業領域だけを使います。

```python
MaximumMatching(n: int)
```

辺のない無向グラフを初期化します。

**構築時間** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**計算量の記号**

n: 頂点の数。m: ``add_edge`` で追加された辺の数。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import MaximumMatching

solver = MaximumMatching(4)
for u, v in [(0, 1), (1, 2), (2, 0), (1, 3)]:
    solver.add_edge(u, v)
result = solver.solve()
result.weight, result.edges  # => (2, [(0, 2), (1, 3)])
```

### `MaximumMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#maximummatchingadd_edge) | 0 始まりの頂点間に無向辺を追加します。 | 償却 O(1) 時間 |
| [`solve`](#maximummatchingsolve) | 現在登録されている辺から最大マッチングを求めます。 | O(n^3 + n m)。単純グラフでは O(n^3)。 |

### `MaximumMatching.add_edge`

[MaximumMatching のメソッド](#maximummatching-メソッド) · [ソース](../matching.py#L134)

```python
add_edge(u: int, v: int) -> None
```

0 始まりの頂点間に無向辺を追加します。多重辺も指定できます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が [0, n) の範囲外の場合。 |
| `ValueError` | 辺が自己ループの場合。 |

**時間計算量** — 償却 O(1) 時間

### `MaximumMatching.solve`

[MaximumMatching のメソッド](#maximummatching-メソッド) · [ソース](../matching.py#L207)

```python
solve() -> MatchingSuccess
```

現在登録されている辺から最大マッチングを求めます。

**戻り値** — マッチした辺の本数と、u < v を満たす頂点対のリストを返します。

**時間計算量** — O(n^3 + n m)。単純グラフでは O(n^3)。

## `MaximumWeightMatching`

[メソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L230) · [Library Checker · general_weighted_matching](../../../test/library_checker/general_weighted_matching.test.py)

一般の無向グラフに対する重み付きマッチングアルゴリズム。

一般（非二部）グラフの最大重みマッチングを求める Edmonds の blossom 法を実装します。

```python
MaximumWeightMatching(n: int)
```

一般グラフの重み付きマッチング用のソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | グラフの頂点数（頂点番号は 0 始まり） |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n^2)

**参考文献** — wleungBVG、https://judge.yosupo.jp/submission/54445。

| 属性 | 説明 |
| --- | --- |
| `n` | グラフの頂点数（頂点番号は 0 始まり） |

**使用例**

```python
from cplib.graph import MaximumWeightMatching

# Create a graph with 4 vertices
matching = MaximumWeightMatching(4)
# Add edges with weights
matching.add_edge(0, 1, 5)
matching.add_edge(1, 2, 11)
matching.add_edge(2, 3, 5)
# Find maximum weight matching
result = matching.solve()
print(result.weight)  # => 11
print(result.edges)  # => [(1, 2)]
```

**計算量の記号** — n：頂点数。

**空間計算量** — O(n^2)

### `MaximumWeightMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#maximumweightmatchingadd_edge) | 頂点 u と v を結ぶ重み付き辺を追加します。 | 償却 O(1) 時間 |
| [`solve`](#maximumweightmatchingsolve) | 重みの合計が最大になるマッチングを求めます。 | O(n^3) |

### `MaximumWeightMatching.add_edge`

[MaximumWeightMatching のメソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L318)

```python
add_edge(u: int, v: int, w: int) -> None
```

頂点 u と v を結ぶ重み付き辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点（0 始まり） |
| `v` | `int` | 2 番目の頂点（0 始まり） |
| `w` | `int` | 辺の重み |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が [0, n) の範囲外の場合。 |
| `ValueError` | 辺が自己ループの場合。 |

**注意点**

同じ端点を結ぶ辺では最大の重みを保持します。空のマッチングも解として許されるため、重みが 0 以下の辺は省けます。

**時間計算量** — 償却 O(1) 時間

### `MaximumWeightMatching.solve`

[MaximumWeightMatching のメソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L602)

```python
solve() -> MatchingResult
```

重みの合計が最大になるマッチングを求めます。

各呼び出しでは登録済みの辺からマッチングを再計算します。呼び出しの間に辺を追加できます。整数重みは上限がなく、計算量は算術演算の回数で数えます。

**戻り値** — 重みの合計とマッチした辺の一覧を含む MatchingResult。

**使用例**

```python
from cplib.graph import MaximumWeightMatching

matching = MaximumWeightMatching(4)
matching.add_edge(0, 1, 2)
matching.add_edge(1, 2, 3)
matching.add_edge(2, 3, 4)
matching.add_edge(3, 0, 1)
result = matching.solve()
print(result.weight)  # 6
print(result.edges)   # [(0, 1), (2, 3)]
```

**時間計算量** — O(n^3)

## `MinimumWeightPerfectMatching`

[メソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L663)

一般グラフ（非二部グラフ）の最小重み**完全**マッチング。

次数 1 の頂点に接続する辺を確定し、残った連結成分を個別に解きます。孤立頂点や頂点数が奇数の成分があれば、完全マッチングは存在しません。

各成分で、どのマッチングの総費用よりも大きい C を取り、費用 c を重み C - c に変換します。これにより、``MaximumWeightMatching`` は辺数を最大化し、その中で費用を最小化します。

```python
MinimumWeightPerfectMatching(n: int)
```

最小重み完全マッチングのインスタンスを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数は 0 を含む非負の偶数です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負または奇数の場合。 |

**構築時間** — O(n)

**使用例**

```python
from cplib.graph import MinimumWeightPerfectMatching

mwpm = MinimumWeightPerfectMatching(4)
mwpm.add_edge(0, 1, 1)
mwpm.add_edge(1, 2, 5)
mwpm.add_edge(2, 3, 1)
mwpm.add_edge(3, 0, 5)
result = mwpm.solve()
result.weight  # => 2
sorted(result.edges)  # => [(0, 1), (2, 3)]
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負または奇数の場合。 |

**空間計算量** — 辺の保持に O(n + m)。

**計算量の記号**

n は頂点数、m は辺で結ばれた異なる頂点対の数。

### `MinimumWeightPerfectMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#minimumweightperfectmatchingadd_edge) | 最小化の対象となる非負の費用 *cost* を持つ無向辺 (u, v) を追加します。 | 償却 O(1) 時間 |
| [`solve`](#minimumweightperfectmatchingsolve) | 最小重み完全マッチングを求めます。 | O(n + m + 残った各成分の頂点数の 3 乗の和) |

### `MinimumWeightPerfectMatching.add_edge`

[MinimumWeightPerfectMatching のメソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L721)

```python
add_edge(u: int, v: int, cost: int) -> None
```

最小化の対象となる非負の費用 *cost* を持つ無向辺 (u, v) を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点の 0 始まりの番号。 |
| `v` | `int` | 2 番目の頂点の 0 始まりの番号。 |
| `cost` | `int` | 最小化の対象となる辺の費用（非負）。 |

**戻り値** — なし。同じ頂点対には最小の費用だけを残します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が [0, n) の範囲外の場合。 |
| `ValueError` | 辺が自己ループの場合、またはコストが負の場合。 |

**時間計算量** — 償却 O(1) 時間

### `MinimumWeightPerfectMatching.solve`

[MinimumWeightPerfectMatching のメソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L807)

```python
solve() -> MatchingResult
```

最小重み完全マッチングを求めます。

**戻り値**

マッチングの結果。成功時、``weight`` は総費用の最小値、``edges`` は ``u < v`` を満たす元の頂点番号の組のリストです。失敗時は ``success`` が ``False`` になります。頂点数が 0 の場合は、空のマッチングが重み 0 の解になります。

**時間計算量** — O(n + m + 残った各成分の頂点数の 3 乗の和)

**空間計算量** — O(n + m + k^2)。k は残った連結成分の頂点数の最大値です。

## `BipartiteMaximumMatching`

[メソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L845) · [AOJ · GRL_7_A](../../../test/aoj/GRL_7_A.test.py) · [Library Checker · bipartitematching.hopcroft](../../../test/library_checker/bipartitematching.hopcroft.test.py)

貪欲法、DFS、Hopcroft–Karp 法を組み合わせて二部グラフの最大マッチングを求めます。

```python
BipartiteMaximumMatching(n1: int, n2: int)
```

二部マッチングのソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数（添字は 0 始まりで ``0`` から ``n1 - 1``）。 |
| `n2` | `int` | 右側の頂点数（添字は 0 始まりで ``0`` から ``n2 - 1``）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**構築時間** — O(n1)

| 属性 | 説明 |
| --- | --- |
| `n1` | 左側の集合の頂点数 |
| `n2` | 右側の集合に属する頂点数 |
| `graph` | 左側の頂点の隣接リスト。 |

**使用例**

```python
from cplib.graph import BipartiteMaximumMatching

# Job assignment: assign workers to jobs
bm = BipartiteMaximumMatching(3, 3)  # 3 workers, 3 jobs
# Worker 0 can do jobs 0 and 1
bm.add_edge(0, 0)
bm.add_edge(0, 1)
# Worker 1 can do jobs 1 and 2
bm.add_edge(1, 1)
bm.add_edge(1, 2)
# Worker 2 can do job 0
bm.add_edge(2, 0)
result = bm.solve()
result.weight, sorted(result.edges)  # => (3, [(0, 1), (1, 2), (2, 0)])

# Bipartite graph coloring check
bm2 = BipartiteMaximumMatching(4, 4)
# Add edges for a cycle of length 8
for i in range(4):
    bm2.add_edge(i, i)
    bm2.add_edge(i, (i + 1) % 4)
result2 = bm2.solve()
assert result2.weight == 4  # Perfect matching exists
```

**計算量の記号**

n1 は左側の頂点数、n2 は右側の頂点数、m は ``add_edge`` で追加した辺の数。

**空間計算量** — O(n1 + n2 + m)

### `BipartiteMaximumMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartitemaximummatchingadd_edge) | 左側の頂点 u から右側の頂点 v に辺を追加します。 | 償却 O(1) 時間 |
| [`solve`](#bipartitemaximummatchingsolve) | 現在登録されている辺から最大マッチングを求めます。 | O((n1 + n2 + m) sqrt(n1 + n2)) |

### `BipartiteMaximumMatching.add_edge`

[BipartiteMaximumMatching のメソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L914)

```python
add_edge(u: int, v: int) -> None
```

左側の頂点 u から右側の頂点 v に辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `int` | 右側の集合の頂点（0 ≤ v < n2） |

**戻り値** — なし。

**注意点**

- 同じ頂点間の多重辺も追加できます。マッチングにはそのうち 1 本あれば十分です。
- 左側の頂点のみを隣接リストで保持します。
- flow.py の BipartiteMatching API と整合します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が対応する側の範囲外にある場合。 |

**時間計算量** — 償却 O(1) 時間

### `BipartiteMaximumMatching.solve`

[BipartiteMaximumMatching のメソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L1037)

```python
solve() -> MatchingSuccess
```

現在登録されている辺から最大マッチングを求めます。

**戻り値** — マッチした辺の本数と、左頂点の昇順に並べた 0 始まりの (左頂点, 右頂点) の組を返します。

**注意点**

貪欲法で初期化した後、多始点 DFS を最大 32 ラウンド試します。さらに探索が必要なら Hopcroft–Karp 法に切り替えます。どちらの探索も反復で実装しています。

**時間計算量** — O((n1 + n2 + m) sqrt(n1 + n2))

## `linear_sum_assignment`

[ソース](../matching.py#L1074) · [Library Checker · assignment](../../../test/library_checker/assignment.test.py)

長方形の整数行列に対する最適な割り当てを求めます。

頂点数が少ない側のすべての頂点をマッチさせます。辺のない頂点対がある場合は ``BipartiteMinimumWeightMaximumMatching`` または ``BipartiteMaximumWeightMatching`` を使います。

```python
linear_sum_assignment(
    matrix: Sequence[Sequence[int]],
    *,
    maximize: bool = False,
) -> MatchingSuccess
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `matrix` | `Sequence[Sequence[int]]` | 符号付き整数の重みを並べた長方形行列。行と列がそれぞれ左右の頂点に対応します。 |
| `maximize` | `bool` | True なら重みの合計を最大化し、False なら最小化します。 |

**戻り値**

最適な重みの合計と、行番号の昇順に並べた 0 始まりの (行, 列) の組を返します。行数または列数が 0 なら、重み 0 の空マッチングを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行によって長さが異なる場合。 |

**注意点**

Jonker–Volgenant 法に基づく最短増加路法を使います。入力行列は変更しません。

**使用例**

```python
from cplib.graph import linear_sum_assignment

a = [[4, 1, 4], [2, 0, 5]]
result = linear_sum_assignment(a)
result.weight, result.edges  # => (3, [(0, 1), (1, 0)])
linear_sum_assignment(a, maximize=True).weight  # => 9
```

**計算量の記号**

r は行数と列数のうち小さい方、c は大きい方。

**時間計算量** — O(r^2 c + c)

**空間計算量** — 行数が列数以下の最小化では補助領域 O(c)、それ以外では O(r c + c)。

## `BipartiteMinimumWeightMaximumMatching`

[メソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L1205)

二部グラフの最大マッチングのうち、重みの合計が最小のものを求めます。

負の重みも指定できます。すべての辺の重みが行列で与えられる場合、``linear_sum_assignment(matrix)`` を使えば辺の登録を省けます。

```python
BipartiteMinimumWeightMaximumMatching(n1: int, n2: int)
```

費用行列を確保せずに左右の頂点集合を初期化します。

**構築時間** — O(min(n1, n2))

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数。 |
| `n2` | `int` | 右側の頂点数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**使用例**

```python
from cplib.graph import BipartiteMinimumWeightMaximumMatching

solver = BipartiteMinimumWeightMaximumMatching(3, 4)
solver.add_edge(0, 0, 5)
solver.add_edge(0, 1, 3)
solver.add_edge(1, 1, 2)
solver.add_edge(1, 2, 4)
solver.add_edge(2, 2, 1)
solver.add_edge(2, 3, 6)
result = solver.solve()
result.weight, len(result.edges)  # => (8, 3)
solver.add_edge(2, 2, -1)
solver.solve(method='sparse').weight  # => 6
```

**計算量の記号**

r は左右の頂点数のうち小さい方、c は大きい方。m は辺で結ばれた異なる頂点対の数。

**空間計算量** — O(r + m)

### `BipartiteMinimumWeightMaximumMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartiteminimumweightmaximummatchingadd_edge) | 左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。 | 償却 O(1) 時間 |
| [`solve`](#bipartiteminimumweightmaximummatchingsolve) | マッチする辺の本数を最大化し、その中で重みの合計を最小化します。 | 密グラフ用は O(r^2 c + c)、疎グラフ用は O(c + r m log(m + 2))。 |

### `BipartiteMinimumWeightMaximumMatching.add_edge`

[BipartiteMinimumWeightMaximumMatching のメソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L1255)

```python
add_edge(u: int, v: int, w: int) -> None
```

左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `int` | 右側の集合の頂点（0 ≤ v < n2） |
| `w` | `int` | 整数の重み。負の値も指定できます。 |

**戻り値** — なし。同じ頂点対には最小の重みだけを残します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が対応する側の範囲外にある場合。 |

**時間計算量** — 償却 O(1) 時間

### `BipartiteMinimumWeightMaximumMatching.solve`

[BipartiteMinimumWeightMaximumMatching のメソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L1342)

```python
solve(*, method: Literal['auto', 'dense', 'sparse'] = 'auto') -> MatchingSuccess
```

マッチする辺の本数を最大化し、その中で重みの合計を最小化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `method` | `Literal['auto', 'dense', 'sparse']` | ``'auto'`` は辺の密度に応じて解法を選びます。``'dense'`` は長方形の費用行列、``'sparse'`` は隣接リストと二分ヒープを使います。 |

**戻り値**

最適な重みの合計と、左頂点の昇順に並べた 0 始まりの (左頂点, 右頂点) の組を返します。辺がなければ、重み 0 の空マッチングを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 未知の解法を指定した場合。 |

**注意点**

呼び出すたびに最初から解くため、求解後に辺を追加できます。最適解が複数ある場合、解法によって返す頂点対が異なることがあります。

**時間計算量** — 密グラフ用は O(r^2 c + c)、疎グラフ用は O(c + r m log(m + 2))。

**空間計算量** — 密グラフ用は O(r c + c)、疎グラフ用は O(c + m)。

## `EdgeCoverResult`

[ソース](../matching.py#L1405)

重みの合計が最小の辺被覆です。

```python
EdgeCoverResult(weight: int, edges: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `weight` | 選んだ辺の重みの合計。 |
| `edges` | 入力の辺列における 0 始まりの添字を昇順に並べた列。 |

**空間計算量** — O(m)

## `minimum_weight_bipartite_edge_cover`

[ソース](../matching.py#L1420)

二部グラフの全頂点を覆う辺を、費用の合計が最小になるように選びます。

```python
minimum_weight_bipartite_edge_cover(
    n1: int,
    n2: int,
    edges: Sequence[tuple[int, int, int]],
) -> EdgeCoverResult | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数。 |
| `n2` | `int` | 右側の頂点数。 |
| `edges` | `Sequence[tuple[int, int, int]]` | 左右の頂点にそれぞれ 0 から番号を付けた (左頂点, 右頂点, 費用) の列。多重辺や負の費用も使えます。 |

**戻り値** — 最小費用の辺被覆。孤立頂点がある場合は None です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |
| `IndexError` | 端点が対応する側の頂点範囲外にある場合。 |

**時間計算量**

頂点数を n、辺数を m、左右の頂点数の小さい方を r として O(n + m + r (m + r) log(m + r + 2))。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import minimum_weight_bipartite_edge_cover

edges = [(0, 0, 4), (0, 1, 1), (1, 0, 2)]
minimum_weight_bipartite_edge_cover(2, 2, edges)  # => EdgeCoverResult(weight=3, edges=[1, 2])
minimum_weight_bipartite_edge_cover(2, 3, edges) is None  # => True
```

## `BipartiteMaximumWeightMatching`

[メソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1496)

二部グラフの最大マッチングのうち、重みの合計が最大のものを求めます。

重みは非負に限ります。すべての辺の重みが行列で与えられる場合、``linear_sum_assignment(matrix, maximize=True)`` を使えば辺の登録を省けます。

```python
BipartiteMaximumWeightMatching(n1: int, n2: int)
```

費用行列を確保せずに左右の頂点集合を初期化します。

**構築時間** — O(min(n1, n2))

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数。 |
| `n2` | `int` | 右側の頂点数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**使用例**

```python
from cplib.graph import BipartiteMaximumWeightMatching

solver = BipartiteMaximumWeightMatching(2, 2)
solver.add_edge(0, 0, 10)
solver.add_edge(0, 1, 1)
solver.add_edge(1, 0, 0)
result = solver.solve()
result.weight, result.edges  # => (1, [(0, 1), (1, 0)])
```

**計算量の記号**

r は左右の頂点数のうち小さい方、c は大きい方。m は辺で結ばれた異なる頂点対の数。

**空間計算量** — O(r + m)

### `BipartiteMaximumWeightMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartitemaximumweightmatchingadd_edge) | 左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。 | 償却 O(1) 時間 |
| [`solve`](#bipartitemaximumweightmatchingsolve) | マッチする辺の本数を最大化し、その中で重みの合計を最大化します。 | 密グラフ用は O(r^2 c + c)、疎グラフ用は O(c + r m log(m + 2))。 |

### `BipartiteMaximumWeightMatching.add_edge`

[BipartiteMaximumWeightMatching のメソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1538)

```python
add_edge(u: int, v: int, w: int) -> None
```

左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `int` | 右側の集合の頂点（0 ≤ v < n2） |
| `w` | `int` | 非負整数の重み。 |

**戻り値** — なし。同じ頂点対には最大の重みだけを残します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が対応する側の範囲外にある場合。 |
| `ValueError` | w が負の場合。 |

**時間計算量** — 償却 O(1) 時間

### `BipartiteMaximumWeightMatching.solve`

[BipartiteMaximumWeightMatching のメソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1563)

```python
solve(*, method: Literal['auto', 'dense', 'sparse'] = 'auto') -> MatchingSuccess
```

マッチする辺の本数を最大化し、その中で重みの合計を最大化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `method` | `Literal['auto', 'dense', 'sparse']` | ``'auto'`` は辺の密度に応じて解法を選びます。``'dense'`` は長方形の費用行列、``'sparse'`` は隣接リストと二分ヒープを使います。 |

**戻り値**

最適な重みの合計と、左頂点の昇順に並べた 0 始まりの (左頂点, 右頂点) の組を返します。辺がなければ、重み 0 の空マッチングを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 未知の解法を指定した場合。 |

**注意点**

呼び出すたびに最初から解くため、求解後に辺を追加できます。最適解が複数ある場合、解法によって返す頂点対が異なることがあります。

**時間計算量** — 密グラフ用は O(r^2 c + c)、疎グラフ用は O(c + r m log(m + 2))。

**空間計算量** — 密グラフ用は O(r c + c)、疎グラフ用は O(c + m)。
