<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.counting

[English](counting.md)

[パッケージガイド](../README.ja.md) · [ソース](../counting.py)

[`chromatic_number`](#chromatic_number) · [`chromatic_polynomial`](#chromatic_polynomial) · [`count_spanning_trees`](#count_spanning_trees) · [`count_rooted_arborescences`](#count_rooted_arborescences) · [`kirchhoff_theorem`](#kirchhoff_theorem) · [`induced_subgraph`](#induced_subgraph) · [`count_eulerian_circuits`](#count_eulerian_circuits) · [`best_theorem`](#best_theorem)

## `chromatic_number`

[ソース](../counting.py#L134) · [Library Checker · chromatic_number](../../../test/library_checker/chromatic_number.test.py)

単純無向グラフの彩色数を返します。

```python
chromatic_number(graph: Graph) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力となる無向グラフ。 |

**戻り値**

隣接する頂点が異なる色になるように彩色するときの最小色数。自己ループがあれば ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフの場合。 |

**時間計算量**

- ``O(n 2^n)``

**空間計算量**

- ``O(2^n)``

**使用例**

```python
from cplib.graph import Graph, chromatic_number

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
chromatic_number(graph)  # => 3
```

## `chromatic_polynomial`

[ソース](../counting.py#L194) · [Library Checker · chromatic_polynomial](../../../test/library_checker/chromatic_polynomial.test.py)

``mod`` を法とする彩色多項式の係数を返します。

返される係数 ``p`` は ``P(G, x) = p[0] + p[1] x + ... + p[n] x^n`` を満たします。

```python
chromatic_polynomial(graph: Graph, mod: int = 998244353) -> FormalPowerSeriesMod
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力となる無向グラフ。 |
| `mod` | `int` | 頂点数より大きい素数を法として指定します。 |

**戻り値**

彩色多項式を表す ``FormalPowerSeriesMod``。グラフに自己ループがある場合は零多項式。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフの場合、または ``mod`` が頂点数より大きい素数でない場合。 |

**時間計算量**

- 部分集合畳み込みに基づく累乗射影による ``O(n^3 2^n)``。

**空間計算量**

- ``O(2^n)``

**使用例**

```python
from cplib.graph import Graph, chromatic_polynomial

graph = Graph(2)
graph.add_edge(0, 1)
chromatic_polynomial(graph).coef  # x**2 - x modulo 998244353  => [0, 998244352, 1]
```

## `count_spanning_trees`

[ソース](../counting.py#L240)

無向グラフにおける全域木の数を数えるための `kirchhoff_theorem` の別名。

```python
count_spanning_trees(graph: Graph, mod: int = 998244353) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | アルゴリズムが使用するグラフ。 |
| `mod` | `int` | 法。 |

**戻り値** — ``mod`` を法とする全域木の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフの場合。 |

**時間計算量**

- ``O(n^3)``

**空間計算量**

- ``O(n^2)``

**使用例**

```python
from cplib.graph import Graph, count_spanning_trees

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
count_spanning_trees(graph)  # => 3
```

## `count_rooted_arborescences`

[ソース](../counting.py#L273)

有向グラフの根付き有向全域木を数える ``kirchhoff_theorem`` の別名。

```python
count_rooted_arborescences(graph: Graph, root: Node, mod: int = 998244353) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `root` | `Node` | 有向全域木の根。 |
| `mod` | `int` | 数え上げに使う法。 |

**戻り値** — int：``mod`` を法とした根付き有向全域木の数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向グラフの場合。 |

**時間計算量**

- ``O(n^3)``

**空間計算量**

- ``O(n^2)``

**使用例**

```python
from cplib.graph import Graph, count_rooted_arborescences

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(0, 2)
count_rooted_arborescences(graph, root=0)  # => 2
```

## `kirchhoff_theorem`

[ソース](../counting.py#L307) · [Library Checker · counting_spanning_tree_directed](../../../test/library_checker/counting_spanning_tree_directed.test.py) · [Library Checker · counting_spanning_tree_undirected](../../../test/library_checker/counting_spanning_tree_undirected.test.py)

キルヒホッフの行列木定理で全域木の個数を求めます。

無向グラフでは全域木の数を返します。有向グラフでは、``root`` を根とする有向全域木の数を返します。

```python
kirchhoff_theorem(graph: Graph, root: Node | None = None, mod: int = 998244353) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |
| `root` | `Node \| None` | ``graph`` が有向グラフの場合の有向全域木の根。 |
| `mod` | `int` | 行列式の計算に使う法。 |

**戻り値** — int：``mod`` を法とした全域木または根付き有向全域木の数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向で、``root`` が省略された場合。 |

**時間計算量**

- 行列式計算が支配的で、通常 ``O(n^3)`` です。

**空間計算量**

- ``O(n^2)``

**使用例**

```python
from cplib.graph import Graph, kirchhoff_theorem

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
kirchhoff_theorem(graph)  # => 1
```

## `induced_subgraph`

[ソース](../counting.py#L375)

指定した頂点集合が誘導する部分グラフを返します。

```python
induced_subgraph(graph: Graph, vertices: list[Node]) -> Graph
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 元のグラフ。 |
| `vertices` | `list[Node]` | 残す頂点を、振り直す頂点番号の順に並べた列。 |

**戻り値**

Graph：頂点 ``i`` が ``vertices[i]`` に対応する誘導部分グラフ。元の辺の多重度、自己ループ、重みを保持します。

**時間計算量**

- ``O(\sum_{v \in S} \deg(v))`` となります。ここで ``S`` は ``vertices`` を表します。

**空間計算量**

- ``O(|S| + m_S)``。``m_S`` はグラフの内部表現が数える誘導部分グラフの辺の本数です。

**使用例**

```python
from cplib.graph import Graph, induced_subgraph

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
subgraph = induced_subgraph(graph, [0, 2])
subgraph.n, subgraph.m  # => (2, 0)
```

## `count_eulerian_circuits`

[ソース](../counting.py#L418)

有向グラフのオイラー閉路を数える `best_theorem` の別名。

```python
count_eulerian_circuits(graph: Graph, mod: int = 998244353) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | アルゴリズムが使用するグラフ。 |
| `mod` | `int` | 法。 |

**戻り値** — ``mod`` を法とするオイラー閉路の数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向グラフの場合。 |

**時間計算量**

- ``O(n^3 + m)``

**空間計算量**

- ``O(n^2 + m)``

**使用例**

```python
from cplib.graph import Graph, count_eulerian_circuits

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
count_eulerian_circuits(graph)  # => 1
```

## `best_theorem`

[ソース](../counting.py#L449) · [Library Checker · counting_eulerian_circuits](../../../test/library_checker/counting_eulerian_circuits.test.py)

BEST 定理で有向グラフのオイラー閉路数を求めます。

```python
best_theorem(graph: Graph, mod: int = 998244353) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `mod` | `int` | 数え上げに使う法。 |

**戻り値** — int 型の、``mod`` を法としたオイラー閉路の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向グラフの場合。 |

**時間計算量**

- 孤立頂点を除く部分グラフでのキルヒホッフの行列木定理の計算が支配的で、通常 ``O(n^3)`` です。

**空間計算量**

- ``O(n^2)``

**使用例**

```python
from cplib.graph import Graph, best_theorem

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
best_theorem(graph)  # => 0
```
