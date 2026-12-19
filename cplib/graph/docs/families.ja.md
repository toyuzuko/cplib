<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.families

[English](families.md)

[パッケージガイド](../README.ja.md) · [ソース](../families.py)

[`FunctionalGraph`](#functionalgraph) · [`Namori`](#namori) · [`Pseudoforest`](#pseudoforest) · [`CactusGraph`](#cactusgraph)

## `FunctionalGraph`

[メソッド](#functionalgraph-メソッド) · [ソース](../families.py#L189)

閉路に分解でき、オプションで歩道上の値を集約できる関数グラフ。

各頂点からちょうど 1 本の有向辺が出ます。歩道上の集約には次の値と演算を使います。

- ``start_values[v]`` は、``v`` から移動する前に得られる寄与値です。
- ``step_values[v]`` は、辺 ``v -> to[v]`` を通るときに集約に加える値です。
- ``op`` は結合的でなければなりません。

```python
FunctionalGraph(
    to: Sequence[int],
    start_values: Sequence[ValueT] | None = None,
    step_values: Sequence[ValueT] | None = None,
    op: Callable[[ValueT, ValueT], ValueT] | None = None,
)
```

遷移先配列から関数グラフを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `to` | `Sequence[int]` | 各頂点の遷移先。``to[v]`` はすべて ``[0, n)`` の範囲内である必要があります。 |
| `start_values` | `Sequence[ValueT] \| None` | ``v`` から移動する前に集約に加える値。省略可能です。 |
| `step_values` | `Sequence[ValueT] \| None` | 辺 ``v -> to[v]`` を通るときに集約に加える値。省略可能です。 |
| `op` | `Callable[[ValueT, ValueT], ValueT] \| None` | ``prod`` に使う結合的演算。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 遷移先配列に無効な頂点番号が含まれる場合。 |
| `ValueError` | 集約の設定の一部だけが指定された場合。 |
| `ValueError` | 値配列の長さが ``to`` と異なる場合。 |

**構築時間** — O(n)

**初期化の例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0])
fg.cycle_length(0)  # => 3
```

| 属性 | 説明 |
| --- | --- |
| `to` | 関数グラフの遷移先配列。 |
| `n` | 頂点数。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph.from_vertex_values(
    [1, 2, 0],
    [10, 20, 30],
    op=lambda a, b: a + b,
    identity=0,
)
fg.jump(0, 4)  # => 1
fg.hops_to_cycle(2)  # => 0
fg.prod(1, 2)  # => 50
```

### `FunctionalGraph` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_vertex_values`](#functionalgraphfrom_vertex_values) | 頂点の値を使って歩道上の積を計算する関数グラフを作ります。 | O(n) |
| [`from_edge_values`](#functionalgraphfrom_edge_values) | 辺の値を使って歩道上の積を計算する関数グラフを作ります。 | O(n) |
| [`jump`](#functionalgraphjump) | ``v`` から ``k`` ステップ移動した後に到達する頂点を返します。 | O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。 |
| [`get`](#functionalgraphget) | ``v`` から ``k`` ステップ移動した後に到達する頂点を返します。 | O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。 |
| [`prod`](#functionalgraphprod) | ``v`` から出発して最初の ``k`` ステップの集約値を返します。 | O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。 |
| [`cycle_id`](#functionalgraphcycle_id) | ``v`` から到達する閉路の ID を返します。 | O(1) |
| [`cycle_length`](#functionalgraphcycle_length) | ``v`` から最終的に到達する閉路の長さを返します。 | O(1) |
| [`hops_to_cycle`](#functionalgraphhops_to_cycle) | ``v`` から閉路までのステップ数を返します。 | O(1) |
| [`is_on_cycle`](#functionalgraphis_on_cycle) | ``v`` が有向閉路上にあるかどうかを返します。 | O(1) |
| [`cycle_entry`](#functionalgraphcycle_entry) | ``v`` から最初に到達する閉路上の頂点を返します。 | O(1) |

### `FunctionalGraph.from_vertex_values`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L273)

```python
FunctionalGraph.from_vertex_values(
    to: Sequence[int],
    vertex_values: Sequence[ValueT],
    op: Callable[[ValueT, ValueT], ValueT],
    identity: ValueT,
) -> FunctionalGraph[ValueT]
```

頂点の値を使って歩道上の積を計算する関数グラフを作ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `to` | `Sequence[int]` | 関数グラフの遷移先配列。 |
| `vertex_values` | `Sequence[ValueT]` | 頂点に設定する値。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 結合的な二項演算。 |
| `identity` | `ValueT` | ``op`` の単位元。 |

**戻り値** — 頂点の値を集約する FunctionalGraph[ValueT]。

**時間計算量** — O(n)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph.from_vertex_values([1, 2, 0], [1, 2, 3], lambda a, b: a + b, 0)
fg.prod(0, 3)  # => 6
```

### `FunctionalGraph.from_edge_values`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L298)

```python
FunctionalGraph.from_edge_values(
    to: Sequence[int],
    edge_values: Sequence[ValueT],
    op: Callable[[ValueT, ValueT], ValueT],
    identity: ValueT,
) -> FunctionalGraph[ValueT]
```

辺の値を使って歩道上の積を計算する関数グラフを作ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `to` | `Sequence[int]` | 関数グラフの遷移先配列。 |
| `edge_values` | `Sequence[ValueT]` | 辺に設定する値。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 結合的な二項演算。 |
| `identity` | `ValueT` | ``op`` の単位元。 |

**戻り値** — 辺の値を集約する FunctionalGraph[ValueT]。

**時間計算量** — O(n)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph.from_edge_values([1, 2, 0], [4, 5, 6], lambda a, b: a + b, 0)
fg.prod(0, 2)  # => 9
```

### `FunctionalGraph.jump`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L399)

```python
jump(v: int, k: int) -> int
```

``v`` から ``k`` ステップ移動した後に到達する頂点を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 始点。 |
| `k` | `int` | ステップ数。 |

**戻り値** — int：``k`` 回遷移した後に到達する頂点。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |
| `ValueError` | ``k`` が負の場合。 |

**時間計算量** — O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0])
fg.jump(0, 5)  # => 2
```

### `FunctionalGraph.get`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L434)

```python
get(v: int, k: int) -> int
```

``v`` から ``k`` ステップ移動した後に到達する頂点を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 始点。 |
| `k` | `int` | ステップ数。 |

**戻り値** — int：``k`` 回遷移した後に到達する頂点。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |
| `ValueError` | ``k`` が負の場合。 |

**時間計算量** — O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0])
fg.get(1, 3)  # => 1
```

### `FunctionalGraph.prod`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L459)

```python
prod(v: int, k: int) -> ValueT
```

``v`` から出発して最初の ``k`` ステップの集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 始点。 |
| `k` | `int` | ステップ数。 |

**戻り値** — 歩道の先頭から指定位置までの集約値（ValueT）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 集約が未設定の場合、または ``k`` が負の場合。 |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(log k)。ダブリング表の段を追加するたびに O(n) が加わります。

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph.from_edge_values([1, 2, 0], [4, 5, 6], lambda a, b: a + b, 0)
fg.prod(2, 2)  # => 10
```

### `FunctionalGraph.cycle_id`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L502)

```python
cycle_id(v: int) -> int
```

``v`` から到達する閉路の ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：到達可能な有向閉路の 0 始まり ID。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0, 2])
fg.cycle_id(3)  # => 0
```

### `FunctionalGraph.cycle_length`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L526)

```python
cycle_length(v: int) -> int
```

``v`` から最終的に到達する閉路の長さを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — 到達可能な有向閉路の長さ（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0, 2])
fg.cycle_length(3)  # => 3
```

### `FunctionalGraph.hops_to_cycle`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L550)

```python
hops_to_cycle(v: int) -> int
```

``v`` から閉路までのステップ数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — ``v`` から歩道をたどって最初に到達する閉路上の頂点までの距離（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0, 2])
fg.hops_to_cycle(3)  # => 1
```

### `FunctionalGraph.is_on_cycle`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L574)

```python
is_on_cycle(v: int) -> bool
```

``v`` が有向閉路上にあるかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — bool：``v`` が閉路に含まれるかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0, 2])
fg.is_on_cycle(3)  # => False
```

### `FunctionalGraph.cycle_entry`

[FunctionalGraph のメソッド](#functionalgraph-メソッド) · [ソース](../families.py#L598)

```python
cycle_entry(v: int) -> int
```

``v`` から最初に到達する閉路上の頂点を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — ``v`` から歩道をたどって最初に到達する閉路上の頂点（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FunctionalGraph

fg = FunctionalGraph([1, 2, 0, 2, 3])
fg.cycle_entry(4)  # => 2
```

## `Namori`

[メソッド](#namori-メソッド) · [ソース](../families.py#L623)

単純閉路をちょうど 1 つ持つ連結無向グラフ。

葉を順に除いて唯一の閉路を求め、閉路の辺を除いた森の各木では閉路上の頂点を根にします。``Pseudotree`` はこのクラスの別名です。

```python
Namori(graph: Graph)
```

無向グラフからナモリグラフの分解を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 頂点数と辺数がともに ``n`` の連結無向グラフ。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向、非連結、またはナモリグラフでない場合。 |

**構築時間** — O(n log n)

**構築時の空間計算量** — O(n log n)

**初期化の例**

```python
from cplib.graph import Graph, Namori

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(2, 3)
Namori(g).hops_to_cycle(3)  # => 1
```

| 属性 | 説明 |
| --- | --- |
| `graph` | 元の無向グラフ。 |
| `n` | 頂点数。 |
| `cycle` | 唯一の閉路上の頂点を巡回順に並べたもの。 |
| `cycle_edges` | ``cycle`` と同じ順に並べた、唯一の閉路を構成する辺 ID。 |
| `on_cycle` | 各頂点が閉路に含まれるかどうか。 |
| `cycle_index` | 閉路上の頂点では ``cycle`` における位置。それ以外では ``-1``。 |
| `root` | 各頂点が属する木の根にあたる、閉路上の頂点。 |
| `depth` | 各頂点から、閉路上にある自身の木の根までの辺数。 |
| `weighted_depth` | 各頂点から閉路までの重み付き距離。 |
| `parent` | 閉路方向に向かう親。閉路上の頂点では ``-1``。 |
| `parent_edge` | 閉路方向に向かう親への辺。閉路上の頂点では ``-1``。 |
| `branches` | 閉路上にある根ごとにまとめた頂点。 |
| `branch_children` | 閉路の辺を除いて得られる森の子頂点。 |
| `branch_order` | 閉路の辺を除いた森のオイラーツアーの行きがけ順。 |
| `branch_tin` | ``branch_order`` における各頂点の開始時刻。 |
| `branch_tout` | 各頂点の終了時刻（半開区間の終端）。 |
| `branch_size` | 閉路の辺を除いた森の各部分木のサイズ。 |
| `branch_hld_id` | 閉路の辺を除いた森の HLD 順における各頂点の位置。 |
| `branch_hld_rev` | ``branch_hld_id`` の逆対応表。 |
| `branch_hld_top` | 各頂点が属する重パスの先頭頂点。 |
| `branch_heavy` | 各頂点の重い子、または ``-1``。 |

**空間計算量** — O(n log n)

**使用例**

```python
from cplib.graph import Graph, Namori, Pseudotree

Pseudotree is Namori  # => True
g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
namori = Namori(g)
namori.cycle  # => [0, 1, 2]
namori.cycle_root(4)  # => 1
```

### `Namori` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`is_on_cycle`](#namoriis_on_cycle) | ``v`` が唯一の閉路に属するかどうかを返します。 | O(1) |
| [`cycle_hops`](#namoricycle_hops) | 閉路上の 2 頂点を結ぶ 2 通りの経路のうち短い方の距離を返します。 | O(1) |
| [`cycle_dist`](#namoricycle_dist) | 閉路上の 2 頂点を結ぶ 2 通りの経路のうち短い方の重み付き距離を返します。 | O(1) |
| [`cycle_root`](#namoricycle_root) | ``v`` が属する木の根にあたる、閉路上の頂点を返します。 | O(1) |
| [`hops_to_cycle`](#namorihops_to_cycle) | ``v`` から閉路までの距離を返します。 | O(1) |
| [`same_branch`](#namorisame_branch) | 閉路の辺を除いた森で ``u`` と ``v`` が同じ木に属するかどうかを返します。 | O(1) |
| [`is_ancestor_in_branch`](#namoriis_ancestor_in_branch) | 閉路の辺を除いた森で、``ancestor`` が ``v`` の祖先かどうかを返します。 | O(1) |
| [`subtree_range`](#namorisubtree_range) | 閉路の辺を除いた森で、頂点 ``v`` に対応するオイラーツアーの区間を返します。 | O(1) |
| [`branch_path_ranges`](#namoribranch_path_ranges) | 閉路の辺を除いた森で、2 頂点間の経路を覆う HLD 区間を返します。 | O(log n) |
| [`branch_lca`](#namoribranch_lca) | 閉路の辺を除いた森の同じ木に属する 2 頂点の最小共通祖先を返します。 | O(log n) |
| [`hops`](#namorihops) | 2 頂点間の最短距離を返します。 | O(log n) |
| [`dist`](#namoridist) | 2 頂点間の最短重み付き距離を返します。 | O(log n) |
| [`path_length`](#namoripath_length) | 2 頂点間の各単純経路の長さを返します。 | O(log n) |
| [`weighted_path_length`](#namoriweighted_path_length) | 2 頂点間の単純経路それぞれの重み付き長さを返します。 | O(log n) |

### `Namori.is_on_cycle`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L831)

```python
is_on_cycle(v: int) -> bool
```

``v`` が唯一の閉路に属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — bool：``v`` が閉路上にあるかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Namori(g).is_on_cycle(3)  # => False
```

### `Namori.cycle_hops`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L859)

```python
cycle_hops(u: int, v: int) -> int
```

閉路上の 2 頂点を結ぶ 2 通りの経路のうち短い方の距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 閉路上の最初の頂点。 |
| `v` | `int` | 閉路上の 2 番目の頂点。 |

**戻り値** — 閉路上で ``u`` と ``v`` を結ぶ経路の最小辺数（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | いずれかの頂点が閉路上にない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(3, 0)
g.add_edge(1, 4)
Namori(g).cycle_hops(0, 2)  # => 2
```

### `Namori.cycle_dist`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L894)

```python
cycle_dist(u: int, v: int) -> int
```

閉路上の 2 頂点を結ぶ 2 通りの経路のうち短い方の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 閉路上の最初の頂点。 |
| `v` | `int` | 閉路上の 2 番目の頂点。 |

**戻り値** — 閉路上で ``u`` と ``v`` を結ぶ経路の重みの合計の最小値（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | いずれかの頂点が閉路上にない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(4)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 3, 5)
g.add_edge(3, 0, 7)
Namori(g).cycle_dist(0, 2)  # => 5
```

### `Namori.cycle_root`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L933)

```python
cycle_root(v: int) -> int
```

``v`` が属する木の根にあたる、閉路上の頂点を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：閉路に向かって進んだときに到達する閉路上の頂点。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Namori(g).cycle_root(3)  # => 1
```

### `Namori.hops_to_cycle`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L961)

```python
hops_to_cycle(v: int) -> int
```

``v`` から閉路までの距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：``v`` から閉路までの辺数。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Namori(g).hops_to_cycle(3)  # => 1
```

### `Namori.same_branch`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L989)

```python
same_branch(u: int, v: int) -> bool
```

閉路の辺を除いた森で ``u`` と ``v`` が同じ木に属するかどうかを返します。

閉路上の各頂点をそれぞれ別の木の根として扱います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — 2 頂点が閉路上の同じ頂点を根とする木に属するかどうか（bool）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
Namori(g).same_branch(3, 4)  # => True
```

### `Namori.is_ancestor_in_branch`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1022)

```python
is_ancestor_in_branch(ancestor: int, v: int) -> bool
```

閉路の辺を除いた森で、``ancestor`` が ``v`` の祖先かどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ancestor` | `int` | 閉路の辺を除いて得られる森における祖先候補。 |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — 閉路上にある根から ``v`` への一意な経路に ``ancestor`` があるかどうか（bool）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
namori = Namori(g)
namori.is_ancestor_in_branch(1, 4)  # => True
```

### `Namori.subtree_range`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1054)

```python
subtree_range(v: int) -> tuple[int, int]
```

閉路の辺を除いた森で、頂点 ``v`` に対応するオイラーツアーの区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の部分木の根。 |

**戻り値** — tuple[int, int]: ``branch_order`` における半開区間 ``[l, r)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
namori = Namori(g)
l, r = namori.subtree_range(3)
sorted(namori.branch_order[l:r])  # => [3, 4]
```

### `Namori.branch_path_ranges`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1085)

```python
branch_path_ranges(u: int, v: int, edge_query: bool = False) -> list[tuple[int, int]] | None
```

閉路の辺を除いた森で、2 頂点間の経路を覆う HLD 区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |
| `edge_query` | `bool` | 辺を対象とするクエリ用に最後の区間の左端をずらすかどうか。 |

**戻り値**

``branch_hld_id`` 順の半開区間（list[tuple[int, int]]）。2 頂点が別の木に属する場合は ``None``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
Namori(g).branch_path_ranges(1, 4)  # => [(1, 4)]
```

### `Namori.branch_lca`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1118)

```python
branch_lca(u: int, v: int) -> int | None
```

閉路の辺を除いた森の同じ木に属する 2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値**

閉路の辺を除いた森での最小共通祖先（int）。2 頂点が別の木に属する場合は ``None``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
Namori(g).branch_lca(3, 4)  # => 3
```

### `Namori.hops`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1150)

```python
hops(u: int, v: int) -> int
```

2 頂点間の最短距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — ``u`` から ``v`` までの経路の最小辺数（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
Namori(g).hops(4, 2)  # => 3
```

### `Namori.dist`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1185)

```python
dist(u: int, v: int) -> int
```

2 頂点間の最短重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — ``u`` から ``v`` までの経路の重みの合計の最小値（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 0, 10)
g.add_edge(1, 3, 4)
g.add_edge(3, 4, 5)
Namori(g).dist(4, 2)  # => 12
```

### `Namori.path_length`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1220)

```python
path_length(u: int, v: int) -> tuple[int, int]
```

2 頂点間の各単純経路の長さを返します。

閉路の辺を除いた森で 2 頂点が同じ木に属する場合、単純経路は一意で、返す 2 つの値は等しくなります。別の木に属する場合、2 つの値は閉路上の短い方と長い方の経路に対応します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — tuple[int, int]: 単純経路の長さのペア ``(shorter, longer)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(3, 0)
g.add_edge(1, 4)
Namori(g).path_length(4, 3)  # => (3, 3)
```

### `Namori.weighted_path_length`

[Namori のメソッド](#namori-メソッド) · [ソース](../families.py#L1262)

```python
weighted_path_length(u: int, v: int) -> tuple[int, int]
```

2 頂点間の単純経路それぞれの重み付き長さを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — tuple[int, int]: 重み付き単純経路長のペア ``(shorter, longer)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Namori

g = Graph(5)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 0, 10)
g.add_edge(1, 3, 4)
g.add_edge(3, 4, 5)
Namori(g).weighted_path_length(4, 2)  # => (12, 21)
```

## `Pseudoforest`

[メソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1309)

各連結成分が高々 1 つの閉路を持つ無向グラフ。

閉路を含む連結成分は ``Namori`` と同じ方法で分解します。木である連結成分は、任意の代表頂点を根とする 1 本の木として扱います。どちらの成分にも同じ根付き森の API を使えます。

```python
Pseudoforest(graph: Graph)
```

無向グラフから擬森の分解を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 各連結成分が高々 1 つの閉路を持つ無向グラフ。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向であるか、ある連結成分に 2 つ以上の閉路がある場合。 |

**構築時間** — O(n + m + n log n)。森の各木で LCA を求めるための前計算を含みます。

**初期化の例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(6)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(3, 4)
g.add_edge(4, 5)
pf = Pseudoforest(g)
pf.same_component(3, 5)  # => True
```

| 属性 | 説明 |
| --- | --- |
| `graph` | 元の無向グラフ。 |
| `n` | 頂点数。 |
| `component_id` | 各頂点の連結成分 ID。 |
| `components` | 各連結成分の頂点一覧。 |
| `component_has_cycle` | 各連結成分が閉路を含むかどうか。 |
| `on_cycle` | 各頂点が所属する連結成分の閉路上にあるかどうか。 |
| `cycle_index` | 閉路上の頂点なら、その連結成分の閉路上での位置。それ以外は ``-1``。 |
| `root` | 各頂点が属する木の根。閉路がある連結成分では閉路上の頂点、木の連結成分では選んだ根です。 |
| `depth` | ``root`` からの辺数。 |
| `weighted_depth` | ``root`` からの重み付き距離。 |
| `parent` | ``root`` に向かう親。根では ``-1``。 |
| `parent_edge` | 親への辺。根では ``-1``。 |
| `branch_children` | 根付き森における子頂点。 |
| `branch_order` | 根付き森のオイラーツアーの行きがけ順。 |
| `branch_tin` | ``branch_order`` における各頂点の開始時刻。 |
| `branch_tout` | 各頂点の終了時刻（半開区間の終端）。 |
| `branch_size` | 根付き森における各部分木のサイズ。 |
| `branch_hld_id` | 閉路の辺を除いた森の HLD 順における各頂点の位置。 |
| `branch_hld_rev` | ``branch_hld_id`` の逆対応表。 |
| `branch_hld_top` | 各頂点が属する重パスの先頭頂点。 |
| `branch_heavy` | 各頂点の重い子、または ``-1``。 |

**空間計算量** — O(n log n)。森の各木で LCA を求めるためのダブリング表を含みます。

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(7)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(4, 5)
g.add_edge(5, 6)
pf = Pseudoforest(g)
pf.has_cycle(0)  # => True
pf.has_cycle(4)  # => False
```

### `Pseudoforest` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`component_of`](#pseudoforestcomponent_of) | ``v`` の連結成分 ID を返します。 | O(1) |
| [`same_component`](#pseudoforestsame_component) | 2 頂点が同じ連結成分に属するかどうかを返します。 | O(1) |
| [`has_cycle`](#pseudoforesthas_cycle) | ``v`` を含む連結成分に閉路があるかどうかを返します。 | O(1) |
| [`component_cycle`](#pseudoforestcomponent_cycle) | ``v`` を含む連結成分の閉路を返します。 | O(1) |
| [`is_on_cycle`](#pseudoforestis_on_cycle) | ``v`` が属する連結成分の閉路上にあるかどうかを返します。 | O(1) |
| [`cycle_root`](#pseudoforestcycle_root) | ``v`` が属する木の根にあたる、閉路上の頂点を返します。 | O(1) |
| [`hops_to_cycle`](#pseudoforesthops_to_cycle) | ``v`` から、``v`` を含む連結成分の閉路までの距離を返します。 | O(1) |
| [`same_branch`](#pseudoforestsame_branch) | 根付き森で ``u`` と ``v`` が同じ木に属するかどうかを返します。 | O(1) |
| [`is_ancestor_in_branch`](#pseudoforestis_ancestor_in_branch) | 根付き森において、``ancestor`` が ``v`` の祖先であるかどうかを判定します。 | O(1) |
| [`subtree_range`](#pseudoforestsubtree_range) | 根付き森における頂点 ``v`` のオイラーツアー区間を返します。 | O(1) |
| [`branch_path_ranges`](#pseudoforestbranch_path_ranges) | 2 頂点間の根付き森上の経路を覆う HLD 区間を返します。 | O(log n) |
| [`branch_lca`](#pseudoforestbranch_lca) | 根付き森の同じ木に属する 2 頂点の最小共通祖先を返します。 | O(log n) |
| [`cycle_hops`](#pseudoforestcycle_hops) | 連結成分の閉路上で、2 つの閉路頂点間の短い方の距離を返します。 | O(1) |
| [`cycle_dist`](#pseudoforestcycle_dist) | 連結成分の閉路上にある 2 頂点間の短い方の重み付き距離を返します。 | O(1) |
| [`hops`](#pseudoforesthops) | 2 頂点間の最短距離を返します。 | O(log n) |
| [`dist`](#pseudoforestdist) | 2 頂点間の最短重み付き距離を返します。 | O(log n) |
| [`path_length`](#pseudoforestpath_length) | 2 頂点間の各単純経路の長さを返します。 | O(log n) |
| [`weighted_path_length`](#pseudoforestweighted_path_length) | 2 頂点間の単純経路それぞれの重み付き長さを返します。 | O(log n) |

### `Pseudoforest.component_of`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1509)

```python
component_of(v: int) -> int
```

``v`` の連結成分 ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：0 始まりの連結成分 ID。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(2)
pf = Pseudoforest(g)
pf.component_of(1)  # => 1
```

### `Pseudoforest.same_component`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1534)

```python
same_component(u: int, v: int) -> bool
```

2 頂点が同じ連結成分に属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — bool：``u`` と ``v`` が連結しているかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
pf = Pseudoforest(g)
pf.same_component(0, 2)  # => False
```

### `Pseudoforest.has_cycle`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1562)

```python
has_cycle(v: int) -> bool
```

``v`` を含む連結成分に閉路があるかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — ``v`` を含む連結成分が閉路をちょうど 1 つ持つかどうか（bool）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
pf = Pseudoforest(g)
pf.has_cycle(1)  # => True
```

### `Pseudoforest.component_cycle`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1590)

```python
component_cycle(v: int) -> list[int]
```

``v`` を含む連結成分の閉路を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — list[int]：閉路上の頂点を巡回順に並べたリスト。木の連結成分では空リストです。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
Pseudoforest(g).component_cycle(0)  # => [0, 1, 2]
```

### `Pseudoforest.is_on_cycle`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1617)

```python
is_on_cycle(v: int) -> bool
```

``v`` が属する連結成分の閉路上にあるかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — bool：``v`` が連結成分の閉路上にあるかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Pseudoforest(g).is_on_cycle(3)  # => False
```

### `Pseudoforest.cycle_root`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1645)

```python
cycle_root(v: int) -> int
```

``v`` が属する木の根にあたる、閉路上の頂点を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：閉路に向かって進んだときに到達する閉路上の頂点。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |
| `ValueError` | ``v`` を含む連結成分が木の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Pseudoforest(g).cycle_root(3)  # => 1
```

### `Pseudoforest.hops_to_cycle`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1678)

```python
hops_to_cycle(v: int) -> int
```

``v`` から、``v`` を含む連結成分の閉路までの距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — int：``v`` から閉路までの辺数。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |
| `ValueError` | ``v`` を含む連結成分が木の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
Pseudoforest(g).hops_to_cycle(3)  # => 1
```

### `Pseudoforest.same_branch`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1711)

```python
same_branch(u: int, v: int) -> bool
```

根付き森で ``u`` と ``v`` が同じ木に属するかどうかを返します。

木である連結成分は、その成分全体を森の 1 本の木として扱います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — 2 頂点が同じ根を持つ木に属するかどうか（bool）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
Pseudoforest(g).same_branch(3, 4)  # => True
```

### `Pseudoforest.is_ancestor_in_branch`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1744)

```python
is_ancestor_in_branch(ancestor: int, v: int) -> bool
```

根付き森において、``ancestor`` が ``v`` の祖先であるかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ancestor` | `int` | 祖先候補。 |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — 根から ``v`` への経路に ``ancestor`` があるかどうか（bool）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
pf = Pseudoforest(g)
pf.is_ancestor_in_branch(0, 2)  # => True
```

### `Pseudoforest.subtree_range`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1773)

```python
subtree_range(v: int) -> tuple[int, int]
```

根付き森における頂点 ``v`` のオイラーツアー区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の部分木の根。 |

**戻り値** — tuple[int, int]: ``branch_order`` における半開区間 ``[l, r)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
pf = Pseudoforest(g)
pf.subtree_range(1)  # => (1, 3)
```

### `Pseudoforest.branch_path_ranges`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1800)

```python
branch_path_ranges(u: int, v: int, edge_query: bool = False) -> list[tuple[int, int]] | None
```

2 頂点間の根付き森上の経路を覆う HLD 区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |
| `edge_query` | `bool` | 辺を対象とするクエリ用に最後の区間の左端をずらすかどうか。 |

**戻り値**

``branch_hld_id`` 順の半開区間（list[tuple[int, int]]）。2 頂点の属する木の根が異なる場合は ``None``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
pf = Pseudoforest(g)
pf.branch_path_ranges(0, 2)  # => [(0, 3)]
```

### `Pseudoforest.branch_lca`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1831)

```python
branch_lca(u: int, v: int) -> int | None
```

根付き森の同じ木に属する 2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — 最小共通祖先（int）。2 頂点の属する木の根が異なる場合は ``None``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
Pseudoforest(g).branch_lca(1, 2)  # => 1
```

### `Pseudoforest.cycle_hops`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1859)

```python
cycle_hops(u: int, v: int) -> int
```

連結成分の閉路上で、2 つの閉路頂点間の短い方の距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 閉路上の最初の頂点。 |
| `v` | `int` | 閉路上の 2 番目の頂点。 |

**戻り値** — 閉路上で ``u`` と ``v`` を結ぶ経路の最小辺数（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が同じ連結成分の閉路上にない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(3, 0)
Pseudoforest(g).cycle_hops(0, 2)  # => 2
```

### `Pseudoforest.cycle_dist`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1894)

```python
cycle_dist(u: int, v: int) -> int
```

連結成分の閉路上にある 2 頂点間の短い方の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 閉路上の最初の頂点。 |
| `v` | `int` | 閉路上の 2 番目の頂点。 |

**戻り値** — 閉路上で ``u`` と ``v`` を結ぶ経路の重みの合計の最小値（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が同じ連結成分の閉路上にない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(4)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 3, 5)
g.add_edge(3, 0, 7)
Pseudoforest(g).cycle_dist(0, 2)  # => 5
```

### `Pseudoforest.hops`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1929)

```python
hops(u: int, v: int) -> int
```

2 頂点間の最短距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — ``u`` から ``v`` までの経路の最小辺数（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が異なる連結成分に属する場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
Pseudoforest(g).hops(0, 2)  # => 2
```

### `Pseudoforest.dist`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L1967)

```python
dist(u: int, v: int) -> int
```

2 頂点間の最短重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — ``u`` から ``v`` までの経路の重みの合計の最小値（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が異なる連結成分に属する場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(3)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 5)
Pseudoforest(g).dist(0, 2)  # => 7
```

### `Pseudoforest.path_length`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L2005)

```python
path_length(u: int, v: int) -> tuple[int, int]
```

2 頂点間の各単純経路の長さを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — tuple[int, int]: 単純経路の長さのペア ``(shorter, longer)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が異なる連結成分に属する場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(3, 0)
g.add_edge(1, 4)
Pseudoforest(g).path_length(4, 3)  # => (3, 3)
```

### `Pseudoforest.weighted_path_length`

[Pseudoforest のメソッド](#pseudoforest-メソッド) · [ソース](../families.py#L2045)

```python
weighted_path_length(u: int, v: int) -> tuple[int, int]
```

2 頂点間の単純経路それぞれの重み付き長さを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — tuple[int, int]: 重み付き単純経路長のペア ``(shorter, longer)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |
| `ValueError` | 頂点が異なる連結成分に属する場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.graph import Graph, Pseudoforest

g = Graph(5)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 0, 10)
g.add_edge(1, 3, 4)
g.add_edge(3, 4, 5)
Pseudoforest(g).weighted_path_length(4, 2)  # => (12, 21)
```

## `CactusGraph`

[メソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2086)

無向カクタスグラフの分解。

各辺が属する単純閉路は高々 1 つです。グラフは非連結でも構いません。各二重連結成分を、橋 1 本または単純閉路 1 つに対応するブロックとして表します。

```python
CactusGraph(graph: Graph)
```

無向のカクタスグラフを分解します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 無向カクタスグラフ。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向であるか、カクタスグラフでない場合。 |

**構築時間** — O(n + m)

**初期化の例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
cactus = CactusGraph(g)
cactus.blocks_of(1)  # => [0, 1]
```

| 属性 | 説明 |
| --- | --- |
| `graph` | 元の無向グラフ。 |
| `n` | 頂点数。 |
| `block_vertices` | 各ブロックに含まれる頂点。 |
| `block_edges` | 各ブロックに含まれる辺 ID。 |
| `block_has_cycle` | 各ブロックが閉路ブロックかどうか。 |
| `block_cycle` | 各閉路ブロックの頂点を巡回順に並べたリスト。橋ブロックでは空リストです。 |
| `block_cycle_edges` | ``block_cycle`` と同じ順序で並べた閉路辺 ID。 |
| `vertex_blocks` | 各頂点が属するブロックの ID。 |
| `edge_block` | 各辺を含むブロックの ID。 |
| `articulation` | 各頂点が関節点かどうか。 |
| `on_cycle` | 各頂点が少なくとも 1 つの閉路上にあるかどうか。 |
| `block_cut_forest` | ブロックカットフォレストの隣接リスト。 |
| `component_id` | 元の各頂点の連結成分 ID。 |
| `components` | 各連結成分の頂点一覧。 |

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(5)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
g.add_edge(3, 4)
cactus = CactusGraph(g)
cactus.is_on_cycle(1)  # => True
sum(cactus.is_cycle_block(i) for i in range(len(cactus.block_cycle)))  # => 1
```

### `CactusGraph` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`blocks_of`](#cactusgraphblocks_of) | ``v`` が属するブロックの ID を返します。 | O(deg(v)) |
| [`block_of_edge`](#cactusgraphblock_of_edge) | 指定した辺を含むブロックの ID を返します。 | O(1) |
| [`is_articulation`](#cactusgraphis_articulation) | ``v`` が関節点かどうかを返します。 | O(1) |
| [`is_on_cycle`](#cactusgraphis_on_cycle) | ``v`` がカクタスグラフのいずれかの閉路上にあるかを返します。 | O(1) |
| [`is_cycle_block`](#cactusgraphis_cycle_block) | 指定したブロックが単純閉路ブロックかどうかを返します。 | O(1) |
| [`cycle_of_block`](#cactusgraphcycle_of_block) | 閉路ブロックの頂点を巡回順に返します。 | O(k) |
| [`same_block`](#cactusgraphsame_block) | 2 頂点が同じブロックに属するかどうかを返します。 | O(min(b(u), b(v))) |
| [`cycle_hops`](#cactusgraphcycle_hops) | 1 つの閉路ブロックに沿って、2 頂点間の短い方の距離を返します。 | O(k) |
| [`cycle_dist`](#cactusgraphcycle_dist) | 1 つの閉路ブロックに沿った短い方の重み付き距離を返します。 | O(k) |

### `CactusGraph.blocks_of`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2286)

```python
blocks_of(v: int) -> list[int]
```

``v`` が属するブロックの ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — この頂点が属するブロックの ID のリスト（list[int]）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(deg(v))

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
CactusGraph(g).blocks_of(1)  # => [0, 1]
```

### `CactusGraph.block_of_edge`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2314)

```python
block_of_edge(edge: int) -> int
```

指定した辺を含むブロックの ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge` | `int` | 元の辺 ID。 |

**戻り値** — int：``edge`` を含むブロックの ID。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``edge`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
CactusGraph(g).block_of_edge(0)  # => 0
```

### `CactusGraph.is_articulation`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2341)

```python
is_articulation(v: int) -> bool
```

``v`` が関節点かどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — ``v`` を削除すると連結成分数が増えるかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
CactusGraph(g).is_articulation(1)  # => True
```

### `CactusGraph.is_on_cycle`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2369)

```python
is_on_cycle(v: int) -> bool
```

``v`` がカクタスグラフのいずれかの閉路上にあるかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — bool：``v`` がいずれかの閉路ブロックに属するかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
CactusGraph(g).is_on_cycle(3)  # => False
```

### `CactusGraph.is_cycle_block`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2397)

```python
is_cycle_block(block: int) -> bool
```

指定したブロックが単純閉路ブロックかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `block` | `int` | ブロック ID。 |

**戻り値** — bool：``block`` が閉路ブロックかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``block`` が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(2)
g.add_edge(0, 1)
CactusGraph(g).is_cycle_block(0)  # => False
```

### `CactusGraph.cycle_of_block`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2422)

```python
cycle_of_block(block: int) -> list[int]
```

閉路ブロックの頂点を巡回順に返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `block` | `int` | ブロック ID。 |

**戻り値** — list[int]：閉路上の頂点を巡回順に並べたリスト。橋ブロックでは空リストです。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``block`` が範囲外の場合。 |

**時間計算量** — O(k)

**空間計算量** — O(k)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
sorted(CactusGraph(g).cycle_of_block(0))  # => [0, 1, 2]
```

### `CactusGraph.same_block`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2452)

```python
same_block(u: int, v: int) -> bool
```

2 頂点が同じブロックに属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目のクエリ対象の頂点。 |
| `v` | `int` | 2 つ目のクエリ対象の頂点。 |

**戻り値** — bool：``u`` と ``v`` が同じブロックに属するかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が範囲外の場合。 |

**時間計算量** — O(min(b(u), b(v)))

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(1, 3)
CactusGraph(g).same_block(0, 2)  # => True
```

### `CactusGraph.cycle_hops`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2486)

```python
cycle_hops(block: int, u: int, v: int) -> int
```

1 つの閉路ブロックに沿って、2 頂点間の短い方の距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `block` | `int` | 閉路ブロック ID。 |
| `u` | `int` | 閉路ブロック上の最初の頂点。 |
| `v` | `int` | 閉路ブロック上の 2 番目の頂点。 |

**戻り値** — int：``block`` 内で ``u`` と ``v`` を結ぶ閉路辺数の最小値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 添字が範囲外の場合。 |
| `ValueError` | ``block`` が閉路ブロックでない場合、または頂点がその閉路上に存在しない場合。 |

**時間計算量** — O(k)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(3, 0)
CactusGraph(g).cycle_hops(0, 0, 2)  # => 2
```

### `CactusGraph.cycle_dist`

[CactusGraph のメソッド](#cactusgraph-メソッド) · [ソース](../families.py#L2528)

```python
cycle_dist(block: int, u: int, v: int) -> int
```

1 つの閉路ブロックに沿った短い方の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `block` | `int` | 閉路ブロック ID。 |
| `u` | `int` | 閉路ブロック上の最初の頂点。 |
| `v` | `int` | 閉路ブロック上の 2 番目の頂点。 |

**戻り値** — ``block`` 内で ``u`` と ``v`` を結ぶ経路の重みの合計の最小値（int）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 添字が範囲外の場合。 |
| `ValueError` | ``block`` が閉路ブロックでない場合、または頂点がその閉路上に存在しない場合。 |

**時間計算量** — O(k)

**使用例**

```python
from cplib.graph import CactusGraph, Graph

g = Graph(4)
g.add_edge(0, 1, 2)
g.add_edge(1, 2, 3)
g.add_edge(2, 3, 5)
g.add_edge(3, 0, 7)
CactusGraph(g).cycle_dist(0, 0, 2)  # => 5
```
