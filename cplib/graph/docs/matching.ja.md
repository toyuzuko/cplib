<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.matching

[English](matching.md)

[パッケージガイド](../README.ja.md) · [ソース](../matching.py)

[`MatchingSuccess`](#matchingsuccess) · [`MatchingFailure`](#matchingfailure) · [`MaximumWeightMatching`](#maximumweightmatching) · [`MinimumWeightPerfectMatching`](#minimumweightperfectmatching) · [`BipartiteMaximumMatching`](#bipartitemaximummatching) · [`BipartiteMinimumWeightMaximumMatching`](#bipartiteminimumweightmaximummatching) · [`BipartiteMaximumWeightMatching`](#bipartitemaximumweightmatching)

## `MatchingSuccess`

[メソッド](#matchingsuccess-メソッド) · [ソース](../matching.py#L9) · [Library Checker · general_matching](../../../test/library_checker/general_matching.test.py) · [Library Checker · general_weighted_matching](../../../test/library_checker/general_weighted_matching.test.py)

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

[MatchingSuccess のメソッド](#matchingsuccess-メソッド) · [ソース](../matching.py#L39)

```python
__len__() -> int
```

マッチした辺の数を返します。

**戻り値** — マッチした辺の数。

**時間計算量** — O(1)

## `MatchingFailure`

[メソッド](#matchingfailure-メソッド) · [ソース](../matching.py#L52)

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

[MatchingFailure のメソッド](#matchingfailure-メソッド) · [ソース](../matching.py#L77)

```python
__len__() -> int
```

マッチした辺の数を返します。

**戻り値** — 常に ``0``。

**時間計算量** — O(1)

## `MaximumWeightMatching`

[メソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L93) · [Library Checker · general_matching](../../../test/library_checker/general_matching.test.py) · [Library Checker · general_weighted_matching](../../../test/library_checker/general_weighted_matching.test.py)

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
| [`add_edge`](#maximumweightmatchingadd_edge) | 頂点 u と v を結ぶ重み付き辺を追加します。 | O(1) |
| [`solve`](#maximumweightmatchingsolve) | 重みの合計が最大になるマッチングを求めます。 | O(n^3) |

### `MaximumWeightMatching.add_edge`

[MaximumWeightMatching のメソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L176)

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

**時間計算量** — O(1)

### `MaximumWeightMatching.solve`

[MaximumWeightMatching のメソッド](#maximumweightmatching-メソッド) · [ソース](../matching.py#L431)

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

[メソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L489)

一般グラフ（非二部グラフ）の最小重み**完全**マッチング。

`MaximumWeightMatching` を利用するラッパーです。補助グラフで重みを*最大化*すると元のグラフの費用が*最小*になる**完全**マッチングが得られるように、全辺の重みを変換します。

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

**構築時間** — O(1)

**方針**

辺 e の元のコストを *c*ₑ ≥ 0 とします。``C = (n // 2) * max_e c_e + 1`` と定義します。各辺には次の変換後の重みを割り当てます：

``wₑ = C − cₑ``.

* 完全マッチング *M* (|M| = n/2) では次の式が成り立ちます。

Σₑ∈M wₑ = |M|·C − Σₑ∈M cₑ

したがって左辺の最大化は、完全マッチングの中で右辺を最小化することと等価です。
* C はどのマッチングの総費用よりも大きいため、マッチングに辺が 1 本増えることによる利得は、費用の増加分を必ず上回ります。したがって内部の最大重みソルバーは、まずマッチングの辺数を最大化します。得られたマッチングが完全かどうかを確認し、完全でなければ失敗を返します。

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

**空間計算量** — O(n^2 + m)

**計算量の記号**

n: 頂点の数。m: ``add_edge`` で追加された辺の数。

### `MinimumWeightPerfectMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#minimumweightperfectmatchingadd_edge) | 最小化の対象となる非負の費用 *cost* を持つ無向辺 (u, v) を追加します。 | 償却 O(1) 時間 |
| [`solve`](#minimumweightperfectmatchingsolve) | 最小重み完全マッチングを求めます。 | O(n^3 + m) |

### `MinimumWeightPerfectMatching.add_edge`

[MinimumWeightPerfectMatching のメソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L562)

```python
add_edge(u: int, v: int, cost: int) -> None
```

最小化の対象となる非負の費用 *cost* を持つ無向辺 (u, v) を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点の 0 始まりの番号。 |
| `v` | `int` | 2 番目の頂点の 0 始まりの番号。 |
| `cost` | `int` | 最小化の対象となる辺の費用（非負）。 |

**戻り値** — ``None``。solve() 用に辺を記録します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が [0, n) の範囲外の場合。 |
| `ValueError` | 辺が自己ループの場合、またはコストが負の場合。 |

**時間計算量** — 償却 O(1) 時間

### `MinimumWeightPerfectMatching.solve`

[MinimumWeightPerfectMatching のメソッド](#minimumweightperfectmatching-メソッド) · [ソース](../matching.py#L589)

```python
solve() -> MatchingResult
```

最小重み完全マッチングを求めます。

**戻り値**

マッチングの結果。成功時、``weight`` は総費用の最小値、``edges`` は ``u < v`` を満たす元の頂点番号の組のリストです。失敗時は ``success`` が ``False`` になります。頂点数が 0 の場合は、空のマッチングが重み 0 の解になります。

**時間計算量** — O(n^3 + m)

## `BipartiteMaximumMatching`

[メソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L625) · [AOJ · GRL_7_A](../../../test/aoj/GRL_7_A.test.py) · [Library Checker · bipartitematching.hopcroft](../../../test/library_checker/bipartitematching.hopcroft.test.py)

DFS による増加路を使う最大二部マッチングソルバー。

二部グラフの最大マッチングを求めます。一般の最大流アルゴリズムより効率的な、二部グラフ専用のアルゴリズムを使います。

未マッチの左側の頂点すべてを始点に、DFS で繰り返し増加路を探します。未マッチの左側の頂点を根とする交互木の森を保ち、増加路が見つかるまで広げます。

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
| [`solve`](#bipartitemaximummatchingsolve) | DFS による増加路探索で最大二部マッチングを求めます。 | 計算量の上界は O((min(n1, n2) + 1) * (n1 + n2 + m))。 |

### `BipartiteMaximumMatching.add_edge`

[BipartiteMaximumMatching のメソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L702)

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

[BipartiteMaximumMatching のメソッド](#bipartitemaximummatching-メソッド) · [ソース](../matching.py#L728)

```python
solve() -> MatchingSuccess
```

DFS による増加路探索で最大二部マッチングを求めます。

**戻り値**

戻り値 MatchingSuccess の各フィールド
- `weight` は最大マッチングに含まれる辺の数です。
- edges はマッチングに含まれる ``(left_vertex, right_vertex)`` のリスト。左側と右側の頂点にはそれぞれ独立に番号を付けます。
- 二部グラフのマッチングには必ず解が存在するため、`success` は常に `True` です。

**アルゴリズム**

実装では多始点 DFS を使います。
1. 未マッチの左頂点すべてを根とする交互木の森を作ります。
2. 複数の木を同時に DFS で探索します。
3. 未マッチの右頂点が見つかったら、その経路に沿ってマッチングを増やします。
4. すべての木を探索し終えるまで続け、その後また繰り返します。

**実装の詳細**

- pre[v]：交互木における左頂点 v の親
- root[v]：左側の頂点 v を含む木の根
- match_l[u]：左頂点 u にマッチする右頂点（未マッチなら -1）
- match_r[v]：右頂点 v にマッチする左頂点（未マッチなら -1）
- x != -1 の判定に ~x を使います（-1 のビット反転は 0）。

**注意点**

増加路が見つかったラウンドごとにマッチングの辺数が増えます。そのようなラウンドは高々 min(n1, n2) 回で、その後に増加路が見つからないラウンドが 1 回あります。探索する増加路は最短のものに限りません。

**時間計算量** — 計算量の上界は O((min(n1, n2) + 1) * (n1 + n2 + m))。

## `BipartiteMinimumWeightMaximumMatching`

[メソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L799) · [Library Checker · assignment](../../../test/library_checker/assignment.test.py)

ハンガリー法で最大二部マッチングのうち重みの合計が最小のものを求めるソルバー。

二部グラフで、マッチする辺の本数を最大化し、その中で辺の重みの合計を最小化します。割り当て問題の最適解を求めるためにハンガリー法（Kuhn–Munkres 法）を使います。

アルゴリズムの手順は次のとおりです。
1. 二部グラフを費用を成分とする正方行列に変換します。
2. ハンガリー法で最適な割り当てを求めます。
3. 辺数が最大で重みの合計が最小のマッチングを成す辺を取り出します。

```python
BipartiteMinimumWeightMaximumMatching(n1: int, n2: int)
```

最大マッチングのうち重みの合計が最小のものを求めるソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数（添字は 0 始まりで ``0`` から ``n1 - 1``）。 |
| `n2` | `int` | 右側の頂点数（添字は 0 始まりで ``0`` から ``n2 - 1``）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**構築時間** — O(n1 * (n2 + 1))

| 属性 | 説明 |
| --- | --- |
| `n1` | 左側の集合の頂点数 |
| `n2` | 右側の集合に属する頂点数 |
| `cost_matrix` | 辺コストを格納する隣接行列（辺がない場合は inf） |
| `inf` | 辺が存在しないことを表す正の無限大 |

**使用例**

```python
from cplib.graph import BipartiteMinimumWeightMaximumMatching

# Task assignment: assign workers to tasks minimizing total cost
solver = BipartiteMinimumWeightMaximumMatching(3, 4)
# Worker 0 can do task 0 (cost 5) or task 1 (cost 3)
solver.add_edge(0, 0, 5)
solver.add_edge(0, 1, 3)
# Worker 1 can do task 1 (cost 2) or task 2 (cost 4)
solver.add_edge(1, 1, 2)
solver.add_edge(1, 2, 4)
# Worker 2 can do task 2 (cost 1) or task 3 (cost 6)
solver.add_edge(2, 2, 1)
solver.add_edge(2, 3, 6)
result = solver.solve()
result.weight, len(result.edges)  # => (8, 3)

# Handling negative weights
solver2 = BipartiteMinimumWeightMaximumMatching(2, 2)
solver2.add_edge(0, 0, -5)  # Profit of 5
solver2.add_edge(0, 1, 3)
solver2.add_edge(1, 0, 2)
solver2.add_edge(1, 1, -2)  # Profit of 2
result2 = solver2.solve()
assert result2.weight == -7  # Total profit of 7
```

**計算量の記号**

n1 は左側の頂点数、n2 は右側の頂点数。

**空間計算量** — O(n1 n2)

### `BipartiteMinimumWeightMaximumMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartiteminimumweightmaximummatchingadd_edge) | 左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。 | O(1) |
| [`solve`](#bipartiteminimumweightmaximummatchingsolve) | 二部グラフの最大マッチングのうち、重みの合計が最小のものを求めます。 | O(max(n1, n2)^3 + n1 n2) |

### `BipartiteMinimumWeightMaximumMatching.add_edge`

[BipartiteMinimumWeightMaximumMatching のメソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L877)

```python
add_edge(u: int, v: int, w: int) -> None
```

左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `int` | 右側の集合の頂点（0 ≤ v < n2） |
| `w` | `int` | 辺の重み（コスト。負の値も可） |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |

**注意点**

- 同じ頂点間に複数の辺があれば、最小重みを保持します。
- 負の重みに対応しており、利益最大化に利用できます。
- 負の重みを扱うため、アルゴリズム内でオフセットを適用します。

**時間計算量** — O(1)

### `BipartiteMinimumWeightMaximumMatching.solve`

[BipartiteMinimumWeightMaximumMatching のメソッド](#bipartiteminimumweightmaximummatching-メソッド) · [ソース](../matching.py#L959)

```python
solve() -> MatchingSuccess
```

二部グラフの最大マッチングのうち、重みの合計が最小のものを求めます。

**戻り値**

戻り値 MatchingSuccess の各フィールド
- weight は最大マッチングで達成できる重みの合計の最小値。
- `edges` はマッチングに含まれる辺を ``(left_vertex, right_vertex)`` の組で表したリストです。
- success：常に True。空のマッチングも有効解です。

**アルゴリズム**

ハンガリー法は双対変数を管理しながら、以下の処理を繰り返します。
1. 等値部分グラフで増加路を探します。
2. 双対変数を更新し、新たに双対制約の等号を満たす辺を作ります。
3. 正方行列で完全マッチングが見つかるまで続けます。

**注意点**

- 最大マッチングのうち、重みの合計が最小のものを返します。
- オフセットを適用して負の重みを扱います。
- 辺がないグラフでは weight=0、edges=[] を返します。
- このアルゴリズムは常に最適解を求めます。

**時間計算量** — O(max(n1, n2)^3 + n1 n2)

## `BipartiteMaximumWeightMatching`

[メソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1024)

ハンガリー法を使う最大重み二部マッチングのソルバー。

二部グラフの最大マッチングを求め、辺数が同じなら重みの合計が最大のものを選びます。重みを変換し、最大マッチングの中で重みの合計を最小化する問題に帰着します。

```python
BipartiteMaximumWeightMatching(n1: int, n2: int)
```

最大重み二部マッチングのソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数（添字は 0 始まりで ``0`` から ``n1 - 1``）。 |
| `n2` | `int` | 右側の頂点数（添字は 0 始まりで ``0`` から ``n2 - 1``）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**構築時間** — O(n1 * (n2 + 1))

| 属性 | 説明 |
| --- | --- |
| `n1` | 左側の集合の頂点数 |
| `n2` | 右側の集合に属する頂点数 |
| `weight_matrix` | 辺の重みを格納する隣接行列（辺がない場合は -1） |

**使用例**

```python
from cplib.graph import BipartiteMaximumWeightMatching

# Profit maximization: assign workers to projects for maximum profit
solver = BipartiteMaximumWeightMatching(3, 4)
# Worker 0 on project 0 (profit 10) or project 1 (profit 15)
solver.add_edge(0, 0, 10)
solver.add_edge(0, 1, 15)
# Worker 1 on project 1 (profit 20) or project 2 (profit 5)
solver.add_edge(1, 1, 20)
solver.add_edge(1, 2, 5)
# Worker 2 on project 2 (profit 8) or project 3 (profit 12)
solver.add_edge(2, 2, 8)
solver.add_edge(2, 3, 12)
result = solver.solve()
result.weight, len(result.edges)  # => (42, 3)

# Handling zero weights
solver2 = BipartiteMaximumWeightMatching(2, 2)
solver2.add_edge(0, 0, 5)
solver2.add_edge(0, 1, 0)
solver2.add_edge(1, 0, 3)
solver2.add_edge(1, 1, 0)   # Break-even
result2 = solver2.solve()
assert result2.weight == 5
```

**計算量の記号**

n1 は左側の頂点数、n2 は右側の頂点数。

**空間計算量** — O(n1 n2)

### `BipartiteMaximumWeightMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartitemaximumweightmatchingadd_edge) | 左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。 | O(1) |
| [`solve`](#bipartitemaximumweightmatchingsolve) | 最大重み二部マッチングを求めます。 | O(max(n1, n2)^3 + n1 n2) |

### `BipartiteMaximumWeightMatching.add_edge`

[BipartiteMaximumWeightMatching のメソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1095)

```python
add_edge(u: int, v: int, w: int) -> None
```

左側の頂点 u から右側の頂点 v へ重み付き辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `int` | 右側の集合の頂点（0 ≤ v < n2） |
| `w` | `int` | 辺の非負の重み（利益・価値）。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | w が負の場合。 |

**注意点**

- 同じ頂点間に複数の辺があれば、最大重みを保持します。
- 重み 0 の辺も有効な辺として扱います。

**時間計算量** — O(1)

### `BipartiteMaximumWeightMatching.solve`

[BipartiteMaximumWeightMatching のメソッド](#bipartitemaximumweightmatching-メソッド) · [ソース](../matching.py#L1125)

```python
solve() -> MatchingSuccess
```

最大重み二部マッチングを求めます。

**戻り値**

戻り値 MatchingSuccess の各フィールド
- weight はマッチングの重みの合計の最大値。
- `edges` はマッチングに含まれる辺を ``(left_vertex, right_vertex)`` の組で表したリストです。
- success：常に True。空のマッチングも有効解です。

**アルゴリズム**

次の変換で最大重みマッチングを最小重みマッチングに帰着します：
1. 重みを w' = max_weight + 1 - w に変換します。
2. 変換後の重みで、最大マッチングの中で重みの合計が最小のものを求めます。
3. 重みの変換を元に戻して、合計重みを最大化する解を得ます。

**注意点**

- まず辺数を最大化し、その条件下で合計重みも最大化します。
- 辺がないグラフでは weight=0、edges=[] を返します。
- 内部で BipartiteMinimumWeightMaximumMatching を使用します。

**時間計算量** — O(max(n1, n2)^3 + n1 n2)
