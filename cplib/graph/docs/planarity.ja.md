<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.planarity

[English](planarity.md)

[パッケージガイド](../README.ja.md) · [ソース](../planarity.py)

[`PlanarEmbeddingResult`](#planarembeddingresult) · [`PlanarFacesResult`](#planarfacesresult) · [`is_planar`](#is_planar) · [`planar_embedding`](#planar_embedding) · [`planar_faces`](#planar_faces) · [`planar_dual`](#planar_dual)

## `PlanarEmbeddingResult`

[ソース](../planarity.py#L13)

元の辺 ID を保持する平面埋め込みのスナップショット。

半辺 ``2 * e`` は ``edges[e]`` の 1 つ目の端点から 2 つ目の端点への向きで、``2 * e + 1`` はその逆向きです。半辺 h の逆向きは ``h ^ 1`` で求まります。自己ループも異なる 2 つの半辺を持ちます。頂点の座標は保持しません。

```python
PlanarEmbeddingResult(
    rotation: list[list[int]],
    edges: list[Edge],
    weights: list[Weight],
    component: list[int],
)
```

| 属性 | 説明 |
| --- | --- |
| `rotation` | 各頂点を始点とする半辺 ID を時計回りに並べたもの。開始位置も埋め込みも一意に定まりません。 |
| `edges` | 元の辺 ID 順に並べた端点ペアのコピー。 |
| `weights` | 元の辺重みを同じ順序で複製したもの。 |
| `component` | 各頂点の連結成分 ID。ID は 0 から始まる連続した番号で、孤立頂点にも連結成分 ID が割り当てられます。 |

面や双対グラフの構築関数にこの結果を渡す際は、格納されたリストを読み取り専用として扱ってください。元のグラフを後から変更しても、この結果には影響しません。

**空間計算量** — O(n + m).

**使用例**

```python
from cplib.graph import Graph, planar_embedding

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
embedding = planar_embedding(graph)
[len(arcs) for arcs in embedding.rotation]  # => [1, 2, 1]
```

## `PlanarFacesResult`

[ソース](../planarity.py#L49)

平面埋め込みにおける面境界と半辺から面への対応。

```python
PlanarFacesResult(boundaries: list[list[list[int]]], face_of_half_edge: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `boundaries` | 面ごとの境界をたどる歩道のリスト。各歩道ではその面が左側になる向きの半辺 ID を並べます。橋の両側を通る場合など、同じ頂点や辺が複数回現れることがあります。 |
| `face_of_half_edge` | 各半辺の左側にある面の ID。 |

面 0 は外面として選んだ面です。グラフが非連結なら、連結成分ごとに面を 1 つ選び、成分を入れ子にせず横に並べて外面を一つにまとめます。そのため、外面には複数の境界の歩道があり得ます。孤立頂点からは歩道が生じません。辺がない場合や空グラフにも外面が 1 つあります。

**空間計算量** — O(n + m).

**使用例**

```python
from cplib.graph import Graph, planar_embedding, planar_faces

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
faces = planar_faces(planar_embedding(graph))
len(faces.boundaries), len(faces.face_of_half_edge)  # => (2, 6)
```

## `is_planar`

[ソース](../planarity.py#L81)

無向グラフが平面埋め込みを持つかどうかを返します。

DFS を反復処理で行い、バケットソートを使う Left-Right 平面性判定法を適用します。入力グラフは変更しません。自己ループと平行辺は無視し、辺の重みは判定に影響しません。非連結グラフや空グラフにも対応します。

```python
is_planar(graph: Graph) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 平面性を判定する無向グラフ。 |

**戻り値** — グラフを平面上に辺の交差なしで描ける場合は True。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向の場合。 |

**時間計算量** — O(n + m)、ここで n と m はそれぞれ入力頂点数と辺数を表します。

**空間計算量** — O(n + m).

**参考文献**

ウルリック・ブランデス『左右平面性判定法』2009 年、第 6.1 節～第 6.2 節。https://www.uni-konstanz.de/algo/publications/b-lrpt-sub.pdf

**使用例**

```python
from cplib.graph import Graph, Node, is_planar

g = Graph(4)
for u in range(4):
    for v in range(u + 1, 4):
        g.add_edge(Node(u), Node(v))
is_planar(g)  # => True
g = Graph(6)
for u in range(3):
    for v in range(3, 6):
        g.add_edge(Node(u), Node(v))
is_planar(g)  # => False
```

## `planar_embedding`

[ソース](../planarity.py#L130)

可能であれば無向グラフの平面埋め込みを構築します。

バケットソートを使う反復型 Left-Right アルゴリズムで処理します。平行辺や自己ループを含む元の辺 ID をすべて保持します。端点と重みは結果に複製され、入力は変更されません。

```python
planar_embedding(graph: Graph) -> PlanarEmbeddingResult | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 非連結または空でもよい無向グラフ。 |

**戻り値** — 各頂点で半辺を時計回りに並べた回転系。平面グラフでなければ None。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向の場合。 |

**時間計算量** — O(n + m).

**空間計算量** — O(n + m).

**参考文献**

ウルリック・ブランデス『左右平面性判定法』2009 年、第 6 節。https://www.uni-konstanz.de/algo/publications/b-lrpt-sub.pdf

**使用例**

```python
from cplib.graph import Graph, Node, planar_embedding

g = Graph(3)
for u, v in ((0, 1), (1, 2), (2, 0)):
    g.add_edge(Node(u), Node(v))
embedding = planar_embedding(g)
embedding is not None  # => True
sorted(h for row in embedding.rotation for h in row)  # => [0, 1, 2, 3, 4, 5]
```

## `planar_faces`

[ソース](../planarity.py#L175)

すべての面を列挙し、各連結成分の外面を面 0 に統合します。

```python
planar_faces(embedding: PlanarEmbeddingResult) -> PlanarFacesResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `embedding` | `PlanarEmbeddingResult` | planar_embedding の結果を変更せずに渡したもの。 |

**戻り値**

境界をたどる歩道と、各半辺の左側にある面。面の順序と各連結成分でどの面を外面とするかは任意です。

**時間計算量** — O(n + m).

**空間計算量** — O(n + m).

**使用例**

```python
from cplib.graph import Graph, Node, planar_embedding, planar_faces

g = Graph(2)
g.add_edge(Node(0), Node(1))
embedding = planar_embedding(g)
faces = planar_faces(embedding)
faces.boundaries  # => [[[0, 1]]]
faces.face_of_half_edge  # => [0, 0]
```

## `planar_dual`

[ソース](../planarity.py#L230)

元の辺 ID を保った重み付き平面双対グラフを構築します。

```python
planar_dual(embedding: PlanarEmbeddingResult) -> Graph
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `embedding` | `PlanarEmbeddingResult` | planar_embedding の結果を変更せずに渡したもの。 |

**戻り値**

planar_faces の面 ID を頂点とする無向グラフ。双対辺 e は半辺 2*e と 2*e+1 に対応する面を結び、重みは embedding.weights[e] です。橋は自己ループになり、多重辺はそのまま残ります。共通の外面として選んだ面の頂点 ID は 0 です。

**時間計算量** — O(n + m).

**空間計算量** — O(n + m).

**使用例**

```python
from cplib.graph import Graph, Node, Weight, planar_dual, planar_embedding

g = Graph(2)
g.add_edge(Node(0), Node(1), Weight(7))
dual = planar_dual(planar_embedding(g))
(dual.n, dual.edges, dual.wt)  # => (1, [(0, 0)], [7])
```
