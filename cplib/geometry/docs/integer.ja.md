<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.geometry.integer

[English](integer.md)

[パッケージガイド](../README.ja.md) · [ソース](../integer.py)

[`Point`](#point) · [`argsort`](#argsort) · [`point_pairs_within_distance`](#point_pairs_within_distance) · [`closest_points`](#closest_points) · [`convex_hull`](#convex_hull) · [`convex_layers`](#convex_layers) · [`furthest_points`](#furthest_points) · [`minimum_enclosing_circle`](#minimum_enclosing_circle) · [`AffineTransform`](#affinetransform) · [`Line`](#line) · [`Segment`](#segment) · [`count_manhattan_intersections`](#count_manhattan_intersections) · [`Circle`](#circle) · [`manhattan_mst`](#manhattan_mst) · [`euclidean_mst`](#euclidean_mst) · [`delaunay_edges`](#delaunay_edges) · [`orient`](#orient) · [`ccw`](#ccw) · [`is_parallel`](#is_parallel) · [`is_orthogonal`](#is_orthogonal) · [`is_convex_polygon`](#is_convex_polygon) · [`contains_point_in_polygon`](#contains_point_in_polygon) · [`contains_point_in_convex_polygon`](#contains_point_in_convex_polygon) · [`polygon_signed_area2`](#polygon_signed_area2) · [`polygon_area2`](#polygon_area2) · [`primitive_direction`](#primitive_direction) · [`line_coefficients`](#line_coefficients) · [`lattice_points_on_segment`](#lattice_points_on_segment) · [`polygon_boundary_lattice_points`](#polygon_boundary_lattice_points) · [`polygon_interior_lattice_points`](#polygon_interior_lattice_points) · [`circle_relation`](#circle_relation) · [`manhattan_distance`](#manhattan_distance) · [`chebyshev_distance`](#chebyshev_distance) · [`manhattan_furthest_points`](#manhattan_furthest_points) · [`convex_polygon_diameter`](#convex_polygon_diameter) · [`minkowski_sum`](#minkowski_sum) · [`half_plane_intersection`](#half_plane_intersection) · [`squared_convex_polygon_distance`](#squared_convex_polygon_distance) · [`ConvexPolygon`](#convexpolygon) · [`squared_convex_polygon_width`](#squared_convex_polygon_width) · [`minimum_bounding_rectangle`](#minimum_bounding_rectangle) · [`delaunay_triangles`](#delaunay_triangles) · [`VoronoiEdge`](#voronoiedge) · [`VoronoiDiagram`](#voronoidiagram) · [`voronoi_diagram`](#voronoi_diagram) · [`DynamicConvexHull`](#dynamicconvexhull)

## `Point`

[メソッド](#point-メソッド) · [ソース](../integer.py#L48)

整数座標を持つ 2 次元点。

点が辞書のキーや集合要素として使用される場合、座標を変更しないでください。計算量の上限は算術演算のみを対象とし、任意精度整数演算のコストは考慮しません。

```python
Point(x: int, y: int)
```

<details><summary>問題の解答例 (12)</summary>

- [AOJ · CGL_4_A](../../../test/aoj/CGL_4_A.test.py)
- [AOJ · CGL_4_C.half_plane](../../../test/aoj/CGL_4_C.half_plane.test.py)
- [AOJ · CGL_6_A](../../../test/aoj/CGL_6_A.test.py)
- [Library Checker · closest_pair](../../../test/library_checker/closest_pair.test.py)
- [Library Checker · convex_layers](../../../test/library_checker/convex_layers.test.py)
- [Library Checker · euclidean_mst](../../../test/library_checker/euclidean_mst.test.py)
- [Library Checker · furthest_pair](../../../test/library_checker/furthest_pair.test.py)
- [Library Checker · manhattanmst](../../../test/library_checker/manhattanmst.test.py)
- [Library Checker · minimum_enclosing_circle.int](../../../test/library_checker/minimum_enclosing_circle.int.test.py)
- [Library Checker · sort_points_by_argument](../../../test/library_checker/sort_points_by_argument.test.py)
- [Library Checker · static_convex_hull.dynamic](../../../test/library_checker/static_convex_hull.dynamic.test.py)
- [Library Checker · static_convex_hull](../../../test/library_checker/static_convex_hull.test.py)

</details>

指定された座標で点を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | X 座標。 |
| `y` | `int` | Y 座標。 |

**構築時間** — O(1)

**初期化の例**

```python
from cplib.geometry.integer import Point

p = Point(3, 4)
(p.x, p.y)  # => (3, 4)
```

| 属性 | 説明 |
| --- | --- |
| `x (int)` | 点の X 座標。 |
| `y (int)` | 点の Y 座標。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point

p, q = Point(3, 4), Point(1, 2)
p + q, p * q, p @ q  # Sum, dot product and cross product  => (Point(4, 6), 11, 2)
```

### `Point` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`scale`](#pointscale) | ベクトルを k で乗算した結果を返します。 | — |
| [`norm2`](#pointnorm2) | ユークリッドノルムの二乗値を返します。 | — |
| [`is_zero`](#pointis_zero) | 両方の座標がゼロになるかどうかを確認します。 | — |
| [`rotate90`](#pointrotate90) | 反時計回りに 90 度回転します。 | — |
| [`sgn`](#pointsgn) | 偏角でのソートに使う点の符号・領域を取得します。 | O(1) |
| [`dot`](#pointdot) | 2 つの点の内積を計算します（静的メソッド）。 | O(1) |
| [`cross`](#pointcross) | 2 つの点の外積を計算します（静的メソッド）。 | O(1) |
| [`squared_distance`](#pointsquared_distance) | 2 点間の二乗距離を計算します。 | O(1) |
| [`__repr__`](#point__repr__) | — | — |
| [`__add__`](#point__add__) | 2 つの点を加算します（ベクトル加算）。 | — |
| [`__sub__`](#point__sub__) | 2 つの点の差を計算します（ベクトル減算）。 | — |
| [`__neg__`](#point__neg__) | 点の各座標の符号を反転します。 | — |
| [`__eq__`](#point__eq__) | 2 つの点が等しいかどうかを確認します。 | — |
| [`__mul__`](#point__mul__) | 2 つの点の内積を計算します。 | — |
| [`__matmul__`](#point__matmul__) | 2 つの点の外積を計算します。 | — |
| [`__lt__`](#point__lt__) | — | — |
| [`__hash__`](#point__hash__) | — | — |

### `Point.scale`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L91)

```python
scale(k: int) -> Point
```

ベクトルを k で乗算した結果を返します。

### `Point.norm2`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L95)

```python
norm2() -> int
```

ユークリッドノルムの二乗値を返します。

### `Point.is_zero`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L99)

```python
is_zero() -> bool
```

両方の座標がゼロになるかどうかを確認します。

### `Point.rotate90`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L103)

```python
rotate90() -> Point
```

反時計回りに 90 度回転します。

### `Point.sgn`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L184)

```python
sgn() -> int
```

偏角でのソートに使う点の符号・領域を取得します。

偏角ソートのため点を 3 群に分けます。x 軸より下（y < 0）は -1、非負の x 軸上（y = 0 かつ x >= 0）は 0、x 軸より上または負の x 軸上（y > 0 または y = 0 かつ x < 0）は 1 です。

**戻り値** — -1、0、または 1。点の位置が x 軸に対してどの位置にあるかに応じて決定されます。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point

Point(2, 0).sgn()  # => 0
```

### `Point.dot`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L214)

```python
Point.dot(p1: 'Point', p2: 'Point') -> int
```

2 つの点の内積を計算します（静的メソッド）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 点目。 |
| `p2` | `'Point'` | 2 点目。 |

**戻り値** — ベクトル p1 と p2 の内積。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point

Point.dot(Point(1, 2), Point(3, 4))  # => 11
```

### `Point.cross`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L235)

```python
Point.cross(p1: 'Point', p2: 'Point') -> int
```

2 つの点の外積を計算します（静的メソッド）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 点目。 |
| `p2` | `'Point'` | 2 点目。 |

**戻り値** — p1 と p2 の外積。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point

Point.cross(Point(1, 0), Point(0, 1))  # => 1
```

### `Point.squared_distance`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L256)

```python
Point.squared_distance(p1: 'Point', p2: 'Point') -> int
```

2 点間の二乗距離を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 点目。 |
| `p2` | `'Point'` | 2 点目。 |

**戻り値** — 2 点間の距離の二乗。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point

Point.squared_distance(Point(0, 0), Point(3, 4))  # => 25
```

### `Point.__repr__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L107)

```python
__repr__() -> str
```

### `Point.__add__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L110)

```python
__add__(other: 'Point') -> 'Point'
```

2 つの点を加算します（ベクトル加算）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 追加する点。 |

**戻り値** — 2 つの点の和を表す新しい点。

### `Point.__sub__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L121)

```python
__sub__(other: 'Point') -> 'Point'
```

2 つの点の差を計算します（ベクトル減算）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 引く点。 |

**戻り値** — 2 つの点の差を表す新しい Point オブジェクト。

### `Point.__neg__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L132)

```python
__neg__() -> 'Point'
```

点の各座標の符号を反転します。

**戻り値** — 座標が反転された新しい点。

### `Point.__eq__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L140)

```python
__eq__(other: object) -> bool
```

2 つの点が等しいかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較対象とするオブジェクト。 |

**戻り値** — 他のオブジェクトが x 座標と y 座標が等しい Point オブジェクトである場合は True、それ以外の場合は False を返します。

### `Point.__mul__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L153)

```python
__mul__(other: 'Point') -> int
```

2 つの点の内積を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 内積を計算する対象のベクトル。 |

**戻り値** — 内積（スカラー値）

### `Point.__matmul__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L164)

```python
__matmul__(other: 'Point') -> int
```

2 つの点の外積を計算します。

2 次元空間におけるベクトルの外積は、2 つのベクトルによって形成される平行四辺形の符号付き面積を表します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 外積を計算するベクトル。 |

**戻り値**

外積（スカラー値）。self から other への向きが反時計回りなら正、時計回りなら負、共線なら 0 です。

### `Point.__lt__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L179)

```python
__lt__(other: 'Point') -> bool
```

### `Point.__hash__`

[Point のメソッド](#point-メソッド) · [ソース](../integer.py#L207)

```python
__hash__() -> int
```

## `argsort`

[ソース](../integer.py#L279) · [Library Checker · sort_points_by_argument](../../../test/library_checker/sort_points_by_argument.test.py)

原点を中心とした角度で点をソートします。

偏角は (-pi, pi] の範囲で反時計回りに増加します。x 軸より下、非負の x 軸上、x 軸より上、負の x 軸上の順です。原点の偏角は 0 とします。偏角が同じ点は距離で並べ替えず、入力順を保ちます。

```python
argsort(points: list[Point]) -> list[Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | ソートする点のリスト。 |

**戻り値**

元の点オブジェクトを含む新しいリストで、角度順にソートされています。入力リスト自体は再配置されません。

**時間計算量** — O(n log n)、ここで n は点の数を表す

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, argsort

ordered = argsort([Point(0, 1), Point(1, 0), Point(-1, 0)])
[(p.x, p.y) for p in ordered]  # => [(1, 0), (0, 1), (-1, 0)]
```

## `point_pairs_within_distance`

[ソース](../integer.py#L318)

ユークリッド距離が radius 以下の点の添字ペアを列挙します。

```python
point_pairs_within_distance(points: Sequence[Point], radius: int) -> Iterator[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `Sequence[Point]` | 整数座標の点列。同じ座標の点を複数含んでも構いません。 |
| `radius` | `int` | 距離の上限を表す非負整数。 |

**生成する値**

``i < j`` となる各組 ``(i, j)`` を順不同で 1 回ずつ返します。半径 0 では座標が一致する組だけを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 半径が負の場合。 |

**時間計算量** — 列挙する組数を p として期待 O(n + p)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, point_pairs_within_distance

points = [Point(0, 0), Point(3, 4), Point(0, 0)]
sorted(point_pairs_within_distance(points, 5))  # => [(0, 1), (0, 2), (1, 2)]
list(point_pairs_within_distance(points, 0))  # => [(0, 2)]
```

## `closest_points`

[ソース](../integer.py#L364) · [Library Checker · closest_pair](../../../test/library_checker/closest_pair.test.py)

最小のユークリッド距離を持つ点のペアを求めます。

2 次元平面の最近点対を分割統治法で求めます。セグメント木に似た構造を下から構築し、各区間で y 座標順に並んだ配列を保持しながら、左右の子区間の結果から親区間の最近点対を求めます。

```python
closest_points(points: list[Point]) -> tuple[int, int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 2 次元空間内の点を表す Point オブジェクトのリスト。少なくとも 2 つの点を含む必要があります。 |

**戻り値**

全点対のうち距離が最小になる points[i] と points[j] の添字の組 (i, j)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が 2 個未満の場合。 |

**時間計算量** — O(n log n)、ここで n は点の数を表す

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, closest_points

pts = [Point(0, 0), Point(5, 5), Point(1, 1)]
closest_points(pts)  # => (0, 2)
```

## `convex_hull`

[ソース](../integer.py#L475) · [AOJ · CGL_4_A](../../../test/aoj/CGL_4_A.test.py) · [Library Checker · static_convex_hull](../../../test/library_checker/static_convex_hull.test.py)

辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。

各座標について最初の添字を残します。入力が共線の場合、両端点を返します。keep_collinear を指定した場合は、異なるすべての点をソート順に返します。

```python
convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, convex_hull

points = [Point(0, 0), Point(1, 1), Point(4, 0), Point(0, 4)]
convex_hull(points)  # => [0, 2, 3]
```

## `convex_layers`

[ソース](../integer.py#L495) · [Library Checker · convex_layers](../../../test/library_checker/convex_layers.test.py)

異なる整数点からなるオニオン分解層を計算します。

残った点の凸包を求め、その境界上の点をすべて取り除く操作を繰り返します。層番号は 1 から始まります。

```python
convex_layers(points: list[Point]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 異なる点。 |

**戻り値** — ``layers[i]`` は、``points[i]`` が除去される反復処理の番号を示します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 重複する点が与えられた場合。 |

**時間計算量** — ``O(n log^2 n)``

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.geometry.integer import Point, convex_layers

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
convex_layers(triangle + [Point(1, 1)])  # => [1, 1, 1, 2]
```

## `furthest_points`

[ソース](../integer.py#L658) · [Library Checker · furthest_pair](../../../test/library_checker/furthest_pair.test.py)

ユークリッド距離が最大となる点のペアを求めます。

最も離れた 2 点はどちらも凸包上にあるため、凸包に回転キャリパー法を適用して、点集合の直径を与える点対を求めます。

```python
furthest_points(points: list[Point]) -> tuple[int, int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 2 次元空間内の点を表す Point オブジェクトのリスト。少なくとも 2 つの点を含む必要があります。 |

**戻り値**

全点対のうち距離が最大になる points[i] と points[j] の添字の組 (i, j)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が 2 個未満の場合。 |

**使用例**

```python
from cplib.geometry.integer import Point, furthest_points

points = [Point(0, 0), Point(3, 0), Point(0, 4)]
i, j = furthest_points(points)
sorted((i, j))  # => [1, 2]
Point.squared_distance(points[i], points[j])  # => 25
```

**時間計算量** — O(n log n)、ここで n は点の数を表す

**空間計算量** — O(n)

## `minimum_enclosing_circle`

[ソース](../integer.py#L701) · [Library Checker · minimum_enclosing_circle.int](../../../test/library_checker/minimum_enclosing_circle.int.test.py)

空でない点集合を覆う最小の円を厳密に求めて返します。

境界点を特定するには circle.on_circle(p) を使用してください。空の入力は ValueError を発生させます。

```python
minimum_enclosing_circle(points: list[Point]) -> Circle
```

**時間計算量** — 期待 O(n)、最悪 O(n**3)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, minimum_enclosing_circle

circle = minimum_enclosing_circle([Point(0, 0), Point(4, 0), Point(2, 1)])
circle.center == Point(2, 0) and circle.on_circle(Point(4, 0))  # => True
```

## `AffineTransform`

[メソッド](#affinetransform-メソッド) · [ソース](../integer.py#L723)

座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。

既定では恒等変換です。@ で変換を合成し、右側の変換を先に適用します。

```python
AffineTransform(
    a: int = 1,
    b: int = 0,
    c: int = 0,
    d: int = 1,
    tx: int = 0,
    ty: int = 0,
)
```

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import AffineTransform, Point

move = AffineTransform.translation(3, 1) @ AffineTransform.rotation90()
move(Point(2, 1)) == Point(2, 3)  # => True
```

### `AffineTransform` メソッド

| メンバー | 概要 |
| --- | --- |
| [`apply_vector`](#affinetransformapply_vector) | 平行移動を適用せずに変位を変換します。 |
| [`inverse`](#affinetransforminverse) | 有理数で厳密な逆変換を返します。 |
| [`translation`](#affinetransformtranslation) | (dx, dy) だけ平行移動します。 |
| [`scaling`](#affinetransformscaling) | 原点を中心にスケーリングします。sy が省略された場合は均一に拡大縮小します。 |
| [`rotation90`](#affinetransformrotation90) | 原点を中心に、指定された回数の反時計回りの 4 分の 1 回転を行います。 |
| [`determinant`](#affinetransformdeterminant) | 面積に掛かる符号付きの倍率を返します。 |
| [`__call__`](#affinetransform__call__) | 平行移動を含む変換を点に適用します。 |
| [`__matmul__`](#affinetransform__matmul__) | 写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。 |

### `AffineTransform.apply_vector`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../integer.py#L747)

```python
apply_vector(v: Coordinates[int]) -> Point
```

平行移動を適用せずに変位を変換します。

### `AffineTransform.inverse`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../integer.py#L751)

```python
inverse() -> RationalTransform
```

逆変換を有理数で厳密に返します。特異な写像では ValueError が発生します。

### `AffineTransform.translation`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L445)

```python
AffineTransform.translation(dx: int, dy: int) -> Self
```

(dx, dy) だけ平行移動します。

### `AffineTransform.scaling`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L450)

```python
AffineTransform.scaling(sx: int, sy: int | None = None) -> Self
```

原点を中心にスケーリングします。sy が省略された場合は均一に拡大縮小します。

### `AffineTransform.rotation90`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L455)

```python
AffineTransform.rotation90(turns: int = 1) -> Self
```

原点を中心に、指定された回数の反時計回りの 4 分の 1 回転を行います。

### `AffineTransform.determinant`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L460)

```python
determinant() -> int
```

面積に掛かる符号付きの倍率を返します。

### `AffineTransform.__call__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../integer.py#L743)

```python
__call__(p: Coordinates[int]) -> Point
```

平行移動を含む変換を点に適用します。

### `AffineTransform.__matmul__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L464)

```python
__matmul__(other: Self) -> Self
```

写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。

## `Line`

[メソッド](#line-メソッド) · [ソース](../integer.py#L756) · [AOJ · CGL_4_C.half_plane](../../../test/aoj/CGL_4_C.half_plane.test.py)

異なる 2 点を通る有向直線。

```python
Line(start: Point, end: Point)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Line, Point

Line(Point(0, 0), Point(2, 0)).direction()  # => Point(2, 0)
```

### `Line` メソッド

| メンバー | 概要 |
| --- | --- |
| [`direction`](#linedirection) | 終点から始点を引いたベクトルを返します。 |

### `Line.direction`

[Line のメソッド](#line-メソッド) · [ソース](../integer.py#L774)

```python
direction() -> Point
```

終点から始点を引いたベクトルを返します。

## `Segment`

[メソッド](#segment-メソッド) · [ソース](../integer.py#L779) · [AOJ · CGL_6_A](../../../test/aoj/CGL_6_A.test.py)

2 つの端点によって定義される線分。

```python
Segment(start: Point, end: Point)
```

2 つの端点を持つ線分を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `Point` | 線分の始点。 |
| `end` | `Point` | 線分の終点。 |

**構築時間** — O(1)

**初期化の例**

```python
from cplib.geometry.integer import Point, Segment

s = Segment(Point(0, 0), Point(1, 1))
((s.start.x, s.start.y), (s.end.x, s.end.y))  # => ((0, 0), (1, 1))
```

| 属性 | 説明 |
| --- | --- |
| `start (Point)` | 線分の始点。 |
| `end (Point)` | 線分の終点。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, Segment

s1 = Segment(Point(0, 0), Point(2, 2))
s2 = Segment(Point(0, 2), Point(2, 0))
s1.intersects(s2)  # True, they intersect at (1, 1)  => True
```

### `Segment` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`direction`](#segmentdirection) | 終点から始点を引いたベクトルを返します。 | — |
| [`length`](#segmentlength) | 線分のユークリッド長を計算します。 | O(1) |
| [`contains`](#segmentcontains) | 点が線分上にあるかどうかを判定します。 | O(1) |
| [`intersects`](#segmentintersects) | 2 つの線分が交差するかどうかを判定します。 | O(1) |
| [`__eq__`](#segment__eq__) | 2 つの線分が等しいかどうかを確認します。 | — |

### `Segment.direction`

[Segment のメソッド](#segment-メソッド) · [ソース](../integer.py#L798)

```python
direction() -> Point
```

終点から始点を引いたベクトルを返します。

### `Segment.length`

[Segment のメソッド](#segment-メソッド) · [ソース](../integer.py#L838)

```python
length() -> float
```

線分のユークリッド長を計算します。

**戻り値** — 線分の長さを浮動小数点数として返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, Segment

Segment(Point(0, 0), Point(3, 4)).length()  # => 5.0
```

### `Segment.contains`

[Segment のメソッド](#segment-メソッド) · [ソース](../integer.py#L854)

```python
contains(point: Point) -> bool
```

点が線分上にあるかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 確認すべき点。 |

**戻り値** — 点が線分上にある場合は True、それ以外の場合は False を返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, Segment

Segment(Point(0, 0), Point(2, 2)).contains(Point(1, 1))  # => True
```

### `Segment.intersects`

[Segment のメソッド](#segment-メソッド) · [ソース](../integer.py#L873)

```python
intersects(other: 'Segment') -> bool
```

2 つの線分が交差するかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Segment'` | 交差判定を行う線分。 |

**戻り値** — 線分同士が交差している場合（端点が接している場合を含む）は True、それ以外の場合は False を返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, Segment

s1 = Segment(Point(0, 0), Point(2, 2))
s2 = Segment(Point(0, 2), Point(2, 0))
s1.intersects(s2)  # => True
```

### `Segment.__eq__`

[Segment のメソッド](#segment-メソッド) · [ソース](../integer.py#L823)

```python
__eq__(other: object) -> bool
```

2 つの線分が等しいかどうかを確認します。

2 本の線分の両端点が順序を問わず一致すれば、等しいとみなします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較対象とするオブジェクト。 |

**戻り値** — 他のオブジェクトが同じ両端点を持つ線分である場合は True、それ以外の場合は False を返します。

## `count_manhattan_intersections`

[ソース](../integer.py#L900) · [AOJ · CGL_6_A](../../../test/aoj/CGL_6_A.test.py)

水平線分と垂直線分の交点をカウントします。

```python
count_manhattan_intersections(segments: list[Segment]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `segments` | `list[Segment]` | 座標軸に平行な線分。長さ 0 の線分は水平線分に分類します。 |

**戻り値**

交わる水平線分と垂直線分の組の数。端点での接触を含みます。同じ座標で交わる場合も組ごとに数えます。水平線分同士や垂直線分同士の組は数えません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 線分が水平でも垂直でもない場合。 |

**時間計算量** — O(n log n)、ここで n は線分の数です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, Segment, count_manhattan_intersections

base = Segment(Point(0, 0), Point(2, 0))
vertical = Segment(Point(1, -1), Point(1, 1))
count_manhattan_intersections([base, vertical])  # => 1
```

## `Circle`

[メソッド](#circle-メソッド) · [ソース](../integer.py#L971)

中心座標を共通の分母と整数の分子で表して厳密に扱う円。

実際の中心座標は ``(center_num.x / denominator, center_num.y / denominator)`` であり、二乗半径は ``radius_squared_num / denominator^2`` で計算されます。整数中心の円は、従来の ``Circle(center, radius)`` と同様に、公開プロパティ ``center`` と ``radius`` をそのまま保持します。

```python
Circle(center: Point, radius: int)
```

中心点と半径を指定して円を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `center` | `Point` | 円の中心点。 |
| `radius` | `int` | 円の半径（非負の整数）。 |

**構築時間** — O(1)

**初期化の例**

```python
from cplib.geometry.integer import Circle, Point

c = Circle(Point(0, 0), 5)
((c.center.x, c.center.y), c.radius)  # => ((0, 0), 5)
```

| 属性 | 説明 |
| --- | --- |
| `center_num` | 中心座標のスケールされた分子部分。 |
| `denominator` | 中心座標の分母（正の整数）。 |
| `radius_squared_num` | 同じ分母スケールで表した半径の二乗の分子。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

c1 = Circle(Point(0, 0), 5)
c2 = Circle.from_diameter(Point(0, 0), Point(2, 0))
c1.contains(Point(3, 4))  # True
c1.intersects(c2)  # True
```

### `Circle` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_diameter`](#circlefrom_diameter) | 直径の両端点が ``p1`` と ``p2`` である円を構築します。 | O(1) |
| [`from_three_points`](#circlefrom_three_points) | 3 つの点の外接円を構築します。 | O(1) |
| [`center`](#circlecenter) | 整数座標を持つ場合、中心点を返します。 | O(1) |
| [`radius`](#circleradius) | 半径が整数の場合にその値を返します。 | O(1) |
| [`contains`](#circlecontains) | 点が円の内側にあるか、円上にあるかを判定します。 | O(1) |
| [`on_circle`](#circleon_circle) | 点が円の境界上に正確に位置するかどうかを判定します。 | O(1) |
| [`intersects`](#circleintersects) | 2 つの閉じた円盤が重なり合っているかどうかを判定します。 | O(1) |
| [`__eq__`](#circle__eq__) | 2 つの円が等しいかどうかを確認します。 | — |

### `Circle.from_diameter`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1042)

```python
Circle.from_diameter(p1: Point, p2: Point) -> 'Circle'
```

直径の両端点が ``p1`` と ``p2`` である円を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `Point` | 直径の一方の端点。 |
| `p2` | `Point` | 直径のもう一方の端点。 |

**戻り値** — 直径として線分 ``p1-p2`` を持つ正確な円。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

c = Circle.from_diameter(Point(0, 0), Point(1, 1))
(c.center_num.x, c.center_num.y, c.denominator)  # => (1, 1, 2)
```

### `Circle.from_three_points`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1073)

```python
Circle.from_three_points(p1: Point, p2: Point, p3: Point) -> 'Circle'
```

3 つの点の外接円を構築します。

点が共線の場合、最も遠い 2 点を直径の両端とする円を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `Point` | 1 点目。 |
| `p2` | `Point` | 2 点目。 |
| `p3` | `Point` | 3 点目。 |

**戻り値**

厳密な外接円。入力が共線の場合は最も遠い 2 点を直径の両端とする円。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

c = Circle.from_three_points(Point(0, 0), Point(2, 0), Point(0, 2))
(c.center.x, c.center.y, c.radius_squared_num)  # => (1, 1, 2)
```

### `Circle.center`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1126)

```python
center: Point
```

整数座標を持つ場合、中心点を返します。

**戻り値** — 中心点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 中心の座標が整数でない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

c = Circle(Point(0, 0), 3)
(c.center.x, c.center.y)  # => (0, 0)
```

### `Circle.radius`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1149)

```python
radius: int
```

半径が整数の場合にその値を返します。

**戻り値** — 整数半径。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 中心点または半径が整数でない場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

Circle(Point(0, 0), 3).radius  # => 3
```

### `Circle.contains`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1190)

```python
contains(point: Point) -> bool
```

点が円の内側にあるか、円上にあるかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 確認すべき点。 |

**戻り値** — 点が円の内部または境界上にある場合は True、それ以外の場合は False を返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

Circle(Point(0, 0), 5).contains(Point(3, 4))  # => True
```

### `Circle.on_circle`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1211)

```python
on_circle(point: Point) -> bool
```

点が円の境界上に正確に位置するかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 確認すべき点。 |

**戻り値** — 点が円の境界上にある場合は True、それ以外の場合は False を返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

Circle.from_diameter(Point(0, 0), Point(2, 0)).on_circle(Point(0, 0))  # => True
```

### `Circle.intersects`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1232)

```python
intersects(other: 'Circle') -> bool
```

2 つの閉じた円盤が重なり合っているかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Circle'` | 交差判定を行う円。 |

**戻り値**

2 つの円盤が 1 点でも共有すれば True を返します。外接・内接する場合や、一方が他方に含まれる場合も該当します。円周どうしが交わる必要はありません。from_diameter や from_three_points で構築した中心が有理数座標の円や、半径が整数でない円も厳密に扱います。

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point

Circle(Point(0, 0), 5).intersects(Circle(Point(8, 0), 3))  # => True
```

### `Circle.__eq__`

[Circle のメソッド](#circle-メソッド) · [ソース](../integer.py#L1173)

```python
__eq__(other: object) -> bool
```

2 つの円が等しいかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較対象とするオブジェクト。 |

**戻り値** — 他の図形が同じ中心点と半径を持つ円である場合は True、それ以外の場合は False を返します。

## `manhattan_mst`

[ソース](../integer.py#L1261) · [Library Checker · manhattanmst](../../../test/library_checker/manhattanmst.test.py)

マンハッタン距離を基準とした最小全域木を計算します。

```python
manhattan_mst(points: list[Point]) -> tuple[list[tuple[int, int]], int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 整数座標の点。重複点の入力も許容され、入力リストや座標値は変更されません。 |

**戻り値**

``(edges, total_weight)`` の組。``edges`` には点の添字の組が ``n - 1`` 個入ります（空の入力の場合は 0 個）。入力が空または 1 点の場合、重みの合計は 0 です。

**時間計算量** — O(n log n)、ここで n は点の数を表す

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, manhattan_mst

manhattan_mst([Point(0, 0), Point(1, 0), Point(0, 1)])[1]  # => 2
```

## `euclidean_mst`

[ソース](../integer.py#L1337) · [Library Checker · euclidean_mst](../../../test/library_checker/euclidean_mst.test.py)

ユークリッド距離を基準とした最小全域木を計算します。

ドロネー三角形分割を構築し、その辺にクラスカル法を適用します。辺の比較には距離の二乗を使うため、浮動小数点演算は不要です。

```python
euclidean_mst(points: list[Point]) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 整数座標の点。重複点の入力も許容され、入力リストや座標値は変更されません。 |

**戻り値**

``n - 1`` 組の点添字を辞書順にソートして返します。各組では ``u < v`` が保証されます。空の入力や単一要素の入力に対しては空のリスト [] が返されます。重複する点は長さ 0 の辺で接続されます。

**時間計算量**

O(n log n)。n は点の数を表します。このアルゴリズムは決定論的です。整数演算の回数をカウントしています。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, euclidean_mst

euclidean_mst([Point(0, 0), Point(1, 0), Point(0, 1)])  # => [(0, 1), (0, 2)]
```

## `delaunay_edges`

[ソース](../integer.py#L1388)

ドロネー三角形分割の辺と、重複する点同士を結ぶ辺を返します。

重複点も代表点につなぐので、ユークリッド最小全域木などで元の全添字を扱えます。同一円周上の点には三角形分割を 1 つ選びます。ドロネー三角形分割に使えるすべての辺を含むとは限りません。同一直線上の相異なる点は、その直線に沿って順につなぎます。

```python
delaunay_edges(points: list[Point]) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 平面上の整数座標点。入力リストと座標値は変更されません。 |

**戻り値**

元の点の添字を結ぶ無向辺の組 ``(u, v)``。自己ループや重複する無向辺は含まれません。辺の向きと出力順序は未定義です。空または 1 点の入力では [] を返します。重複点はそれぞれ同じ座標で最初に現れる入力の添字に接続します。

**時間計算量**

計算量は O(n log n) です。ここで n は点の数を表します。この分割統治法による構築手法は決定論的です。整数演算の回数をカウントしており、そのビットコストは座標の値の大きさに依存します。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, delaunay_edges

sorted(tuple(sorted(edge)) for edge in delaunay_edges([Point(0, 0), Point(1, 0), Point(0, 1)]))  # => [(0, 1), (0, 2), (1, 2)]
```

## `orient`

[ソース](../integer.py#L1710)

左方向の場合は+1、右方向の場合は-1、直線上の場合は 0 を返します。

```python
orient(a: Point, b: Point, c: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, orient

orient(Point(0, 0), Point(2, 0), Point(0, 2))  # => 1
```

## `ccw`

[ソース](../integer.py#L1724)

a から b に向かって左折か右折かを判定します。同一直線上の場合は a の手前、線分上、b の先のいずれかに分類します。

```python
ccw(a: Point, b: Point, c: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import ONLINE_FRONT, Point, ccw

ccw(Point(0, 0), Point(2, 0), Point(3, 0)) == ONLINE_FRONT  # => True
```

## `is_parallel`

[ソース](../integer.py#L1743)

方向ベクトルの外積がゼロかどうかをテストします。

```python
is_parallel(a: Line | Segment, b: Line | Segment) -> bool
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Line, Point, is_parallel

axis = Line(Point(0, 0), Point(1, 0))
is_parallel(axis, Line(Point(0, 2), Point(3, 2)))  # => True
```

## `is_orthogonal`

[ソース](../integer.py#L1757)

方向ベクトルの内積がゼロかどうかを判定します。

```python
is_orthogonal(a: Line | Segment, b: Line | Segment) -> bool
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Line, Point, is_orthogonal

axis = Line(Point(0, 0), Point(1, 0))
is_orthogonal(axis, Line(Point(1, 0), Point(1, 2)))  # => True
```

## `is_convex_polygon`

[ソース](../integer.py#L1777)

任意の向きで単純な閉多角形が凸多角形かどうかをテストします。

少なくとも 3 つの頂点を指定し、末尾に始点を重ねないでください。既定では連続する 3 頂点が共線でも構いません。すべての頂点が共線の場合は allow_degenerate=True も必要です。自己交差は確認しません。

```python
is_convex_polygon(
    points: list[Point],
    allow_collinear: bool = True,
    *,
    allow_degenerate: bool = False,
) -> bool
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, is_convex_polygon

is_convex_polygon([Point(0, 0), Point(2, 0), Point(0, 2)])  # => True
```

## `contains_point_in_polygon`

[ソース](../integer.py#L1795)

点を外部（0）、境界上（1）、内部（2）に分類します。

```python
contains_point_in_polygon(points: list[Point], point: Point) -> int
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import POINT_INSIDE_POLYGON, Point, contains_point_in_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_polygon(triangle, Point(1, 1)) == POINT_INSIDE_POLYGON  # => True
```

## `contains_point_in_convex_polygon`

[ソース](../integer.py#L1817)

点を外部（0）、境界上（1）、内部（2）に分類します。

厳密に凸な多角形の頂点を時計回りまたは反時計回りに指定します。末尾に始点を重ねないでください。頂点数が 0、1、2 の凸包も扱えます。

```python
contains_point_in_convex_polygon(points: list[Point], point: Point) -> int
```

**時間計算量** — O(log n)

**使用例**

```python
from cplib.geometry.integer import POINT_ON_POLYGON, Point, contains_point_in_convex_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_convex_polygon(triangle, Point(2, 0)) == POINT_ON_POLYGON  # => True
```

## `polygon_signed_area2`

[ソース](../integer.py#L1834)

符号付き面積の 2 倍を返します。反時計回りの場合が正です。

```python
polygon_signed_area2(points: list[Point]) -> int
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, polygon_signed_area2

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_signed_area2(triangle[::-1])  # => -12
```

## `polygon_area2`

[ソース](../integer.py#L1848)

単純多角形の面積の絶対値の 2 倍を返します。

```python
polygon_area2(points: list[Point]) -> int
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, polygon_area2

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_area2(triangle)  # => 12
```

## `primitive_direction`

[ソース](../integer.py#L1862)

零ベクトルでないベクトルの各座標を、符号を保ったまま座標の最大公約数で割ります。

```python
primitive_direction(vector: Point) -> Point
```

**時間計算量** — 座標範囲 C に対する O(log C)

**使用例**

```python
from cplib.geometry.integer import Point, primitive_direction

primitive_direction(Point(6, -4))  # => Point(3, -2)
```

## `line_coefficients`

[ソース](../integer.py#L1878)

ax+by+c=0 の係数を、最大公約数が 1 で、最初の 0 でない係数が正になるように正規化し、(a,b,c) として返します。

```python
line_coefficients(line: Line | Segment) -> tuple[int, int, int]
```

**時間計算量** — 座標範囲 C に対する O(log C)

**使用例**

```python
from cplib.geometry.integer import Line, Point, line_coefficients

line_coefficients(Line(Point(0, 2), Point(3, 2)))  # => (0, 1, -2)
```

## `lattice_points_on_segment`

[ソース](../integer.py#L1894)

両端点を含む格子点の数を数え、単一点は 1 回としてカウントします。

```python
lattice_points_on_segment(segment: Segment) -> int
```

**時間計算量** — 座標範囲 C に対する O(log C)

**使用例**

```python
from cplib.geometry.integer import Point, Segment, lattice_points_on_segment

lattice_points_on_segment(Segment(Point(0, 0), Point(4, 2)))  # => 3
```

## `polygon_boundary_lattice_points`

[ソース](../integer.py#L1908)

単純な格子多角形の境界上にある格子点の数をカウントします。

```python
polygon_boundary_lattice_points(points: list[Point]) -> int
```

**時間計算量** — 座標境界 C の場合、O(n log C)

**使用例**

```python
from cplib.geometry.integer import Point, polygon_boundary_lattice_points

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_boundary_lattice_points(triangle)  # => 8
```

## `polygon_interior_lattice_points`

[ソース](../integer.py#L1922)

穴がなく面積が正の単純格子多角形にピックの定理を適用します。

```python
polygon_interior_lattice_points(points: list[Point]) -> int
```

**時間計算量** — 座標境界 C の場合、O(n log C)

**使用例**

```python
from cplib.geometry.integer import Point, polygon_interior_lattice_points

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_interior_lattice_points(triangle)  # => 3
```

## `circle_relation`

[ソース](../integer.py#L1939)

2 円の位置関係を包含 (0)、内接 (1)、交差 (2)、外接 (3)、分離 (4) に分類します。

同心円は 0 を返します。点と円の接触で内接と外接が重なる場合は外接を優先します。

```python
circle_relation(a: Circle, b: Circle) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Circle, Point, circle_relation

circle = Circle(Point(0, 0), 1)
circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency  => 3
```

## `manhattan_distance`

[ソース](../integer.py#L1966)

L1 距離を返します。

```python
manhattan_distance(a: Point, b: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, manhattan_distance

manhattan_distance(Point(0, 0), Point(3, -4))  # => 7
```

## `chebyshev_distance`

[ソース](../integer.py#L1979)

L∞距離を返します。

```python
chebyshev_distance(a: Point, b: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, chebyshev_distance

chebyshev_distance(Point(0, 0), Point(3, -4))  # => 4
```

## `manhattan_furthest_points`

[ソース](../integer.py#L1992)

マンハッタン距離を最大にする相異なる添字の組を返します。

```python
manhattan_furthest_points(points: list[Point]) -> tuple[int, int]
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, manhattan_furthest_points

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
sorted(manhattan_furthest_points(triangle))  # => [1, 2]
```

## `convex_polygon_diameter`

[ソース](../integer.py#L2015)

空でない凸多角形について、2 つの元の添字とその二乗距離を返します。

時計回りと反時計回りの両方に対応し、連続する重複点や同一直線上の辺も許容します。

```python
convex_polygon_diameter(points: list[Point]) -> tuple[int, int, int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, convex_polygon_diameter

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
i, j, distance2 = convex_polygon_diameter(triangle)
sorted((i, j)), distance2  # => ([1, 2], 25)
```

## `minkowski_sum`

[ソース](../integer.py#L2052)

凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。

どちらも周に沿って頂点を並べた凸多角形とします。向きは任意で、辺上の点を含められます。点、線分、空集合も扱えます。

```python
minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.integer import Point, minkowski_sum

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
hull = minkowski_sum(triangle, triangle)
len(hull), Point(8, 0) in hull  # => (3, True)
```

## `half_plane_intersection`

[ソース](../integer.py#L2073) · [AOJ · CGL_4_C.half_plane](../../../test/aoj/CGL_4_C.half_plane.test.py)

各有向直線の左側の閉半平面の共通部分を求め、有理数座標の頂点を反時計回りに返します。

共通部分が空なら []、点または線分なら 1 個または 2 個の頂点、非有界なら None を返します。

```python
half_plane_intersection(lines: list[Line]) -> list[RationalPoint] | None
```

**時間計算量** — O(n log n) の有理数演算

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Line, Point, half_plane_intersection

a, b, c = Point(0, 0), Point(4, 0), Point(0, 3)
region = half_plane_intersection([Line(a, b), Line(b, c), Line(c, a)])
len(region)  # => 3
```

## `squared_convex_polygon_distance`

[ソース](../integer.py#L2098)

2 つの閉じた凸多角形間の正確な二乗最小距離を返します。

頂点を周回順に指定してください。点と線分も扱えます。空の入力では ValueError が発生します。多角形が交差または包含関係にある場合は 0 を返します。

```python
squared_convex_polygon_distance(first: list[Point], second: list[Point]) -> Rational
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.integer import Point, squared_convex_polygon_distance

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
other = [Point(6, 0), Point(8, 0), Point(6, 2)]
squared_convex_polygon_distance(triangle, other)  # => Rational(4, 1)
```

## `ConvexPolygon`

[メソッド](#convexpolygon-メソッド) · [ソース](../integer.py#L2134)

接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。

空でない頂点列を時計回りまたは反時計回りに指定し、末尾に始点を重ねないでください。添字は入力に対するものです。構築には O(n)、クエリには O(log n) 時間かかります。

```python
ConvexPolygon(points: list[Point])
```

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import ConvexPolygon, Point

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon = ConvexPolygon(triangle)
polygon.max_dot(Point(1, 1))  # => 4
```

### `ConvexPolygon` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`max_dot_index`](#convexpolygonmax_dot_index) | 方向ベクトルとの内積を最大化する添字を 1 つ返す。 | — |
| [`max_dot`](#convexpolygonmax_dot) | 指定方向との内積の最大値を返します。 | — |
| [`line_intersection`](#convexpolygonline_intersection) | 共通部分の端点を、直線の向きに沿って並べて返します。 | O(log n) |
| [`tangents`](#convexpolygontangents) | 外部の点から引いた接線の接点の頂点添字を (left, right) の順に返します。 | O(log n) |

### `ConvexPolygon.max_dot_index`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../integer.py#L2156)

```python
max_dot_index(direction: Point) -> int
```

方向ベクトルとの内積を最大化する添字を 1 つ返す。

### `ConvexPolygon.max_dot`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../integer.py#L2160)

```python
max_dot(direction: Point) -> int
```

指定方向との内積の最大値を返します。

### `ConvexPolygon.line_intersection`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../integer.py#L2164)

```python
line_intersection(line: Line) -> list[RationalPoint]
```

共通部分の端点を、直線の向きに沿って並べて返します。

交わらない場合は []、1 点で接する場合はその点、辺と重なる場合は両端点を返します。直線を定める 2 点は異なる必要があります。

**時間計算量** — O(log n)

### `ConvexPolygon.tangents`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../_planar.py#L325)

```python
tangents(point: Point) -> tuple[int, int]
```

外部の点から引いた接線の接点の頂点添字を (left, right) の順に返します。

多角形は点から出る最初の半直線の左側、2 本目の半直線の右側にあります。共線の接点がある場合は近い方の頂点を使います。内部または境界上の点では ValueError が発生します。

**時間計算量** — O(log n)

## `squared_convex_polygon_width`

[ソース](../integer.py#L2186)

循環順序で非空の凸多角形の最小二乗幅を返します。

点と線分の幅はゼロです。

```python
squared_convex_polygon_width(points: list[Point]) -> Rational
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, squared_convex_polygon_width

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
squared_convex_polygon_width(triangle)  # => Rational(144, 25)
```

## `minimum_bounding_rectangle`

[ソース](../integer.py#L2210)

凸多角形を囲む最小面積の長方形の反時計回りの角を返します。

頂点を時計回りまたは反時計回りに指定してください。空集合、1 点、または共線の入力では、異なる端点を辞書順に返します。

```python
minimum_bounding_rectangle(points: list[Point]) -> list[RationalPoint]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, minimum_bounding_rectangle

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
len(minimum_bounding_rectangle(triangle))  # => 4
```

## `delaunay_triangles`

[ソース](../integer.py#L2261)

delaunay_edges で使用される三角形分割の反時計回り面を列挙します。

各三つ組では、元の点列での添字が最小の頂点を先頭にします。座標が重複する場合は最初に現れた点を使います。すべての点が一直線上にある場合、有界な面はありません。

```python
delaunay_triangles(points: list[Point]) -> list[tuple[int, int, int]]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, delaunay_triangles

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
faces = delaunay_triangles(triangle)
[sorted(face) for face in faces]  # => [[0, 1, 2]]
```

## `VoronoiEdge`

[ソース](../integer.py#L2282)

2 つの母点を結ぶドロネー辺に対応するボロノイ辺。`origin + t * direction` で表します。

線分の場合、終点は `end` です。半直線なら `t >= 0`、垂直二等分線全体（`is_line`）なら `t` は任意の実数です。方向ベクトルの 2 成分は互いに素です。

```python
VoronoiEdge(
    sites: tuple[int, int],
    origin: RationalPoint,
    direction: Point,
    end: RationalPoint | None,
    is_line: bool,
)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.integer import Point, voronoi_diagram

diagram = voronoi_diagram([Point(0, 0), Point(2, 0)])
edge = diagram.edges[0]
edge.is_line, edge.end is None  # => (True, True)
```

## `VoronoiDiagram`

[ソース](../integer.py#L2305)

有限のボロノイ頂点、垂直二等分線上のボロノイ辺、各母点の領域を囲む辺の添字を保持します。

各母点の領域（セル）は、境界をなす辺の添字を順不同で並べたリストで表します。同じ座標の母点は代表点と同じリストを共有します。母点の座標が 1 種類だけの場合は平面全体がセルとなり、リストは空です。

```python
VoronoiDiagram(vertices: list[RationalPoint], edges: list[VoronoiEdge], cells: list[list[int]])
```

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, voronoi_diagram

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
diagram = voronoi_diagram(triangle)
[len(cell) for cell in diagram.cells]  # => [2, 2, 2]
```

## `voronoi_diagram`

[ソース](../integer.py#L2326)

頂点を有理数で厳密に表す最近点ボロノイ図を構築します。

外接円が同じドロネー三角形は、同じボロノイ頂点に対応します。長さ 0 の双対辺と、同じ座標の母点どうしを結ぶ辺に対応する双対辺は生成しません。すべての母点が一直線上にある場合、重複を除いて隣り合う母点の組ごとに、垂直二等分線全体がボロノイ辺になります。

```python
voronoi_diagram(points: list[Point]) -> VoronoiDiagram
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import Point, voronoi_diagram

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
diagram = voronoi_diagram(triangle)
len(diagram.vertices), len(diagram.edges)  # => (1, 3)
```

## `DynamicConvexHull`

[メソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2378) · [Library Checker · static_convex_hull.dynamic](../../../test/library_checker/static_convex_hull.dynamic.test.py)

挿入と削除を任意の順で行える整数座標の点の多重集合です。

登録した点の座標を変更しないでください。要素数には重複点も含みます。AVL 木の各内部ノードが保持するのは、左右の子が表す凸包の共通接線 2 本だけです。更新は O(log^2 n)、点の位置判定と最大内積のクエリは O(log n) 時間です。

```python
DynamicConvexHull(points: list[Point] | None = None)
```

**時間計算量** — O(n log n) の構築時間

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.integer import DynamicConvexHull, Point

hull = DynamicConvexHull([Point(0, 0), Point(2, 0)])
hull.add(Point(1, 3))
hull.max_dot(Point(0, 1))  # => 3
hull.discard(Point(1, 3))  # => True
hull.hull()  # => [Point(0, 0), Point(2, 0)]
```

### `DynamicConvexHull` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`count`](#dynamicconvexhullcount) | p の登録数を返します。 | — |
| [`add`](#dynamicconvexhulladd) | p を 1 つ挿入します。 | — |
| [`discard`](#dynamicconvexhulldiscard) | p が存在すれば 1 つ削除し、成功したかどうかを返します。 | — |
| [`max_dot_point`](#dynamicconvexhullmax_dot_point) | 最大値を達成する点を 1 つ返します。 | — |
| [`max_dot`](#dynamicconvexhullmax_dot) | 最大の内積を返します。 | — |
| [`locate`](#dynamicconvexhulllocate) | contains_point_in_polygon と同じ外側/境界/内側コードを返します。 | — |
| [`hull`](#dynamicconvexhullhull) | 共線点を除いた凸包の頂点を、辞書順最小の頂点から反時計回りに列挙します。 | 凸包の頂点数を h として O(min(n, h log(n + 1)))。 |
| [`__len__`](#dynamicconvexhull__len__) | — | — |

### `DynamicConvexHull.count`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2515)

```python
count(p: Point) -> int
```

p の登録数を返します。

### `DynamicConvexHull.add`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2519)

```python
add(p: Point) -> None
```

p を 1 つ挿入します。

### `DynamicConvexHull.discard`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2527)

```python
discard(p: Point) -> bool
```

p が存在すれば 1 つ削除し、成功したかどうかを返します。

### `DynamicConvexHull.max_dot_point`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2541)

```python
max_dot_point(direction: Point) -> Point
```

最大化する点を 1 つ返します。空の入力は ValueError を発生させます。

### `DynamicConvexHull.max_dot`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2554)

```python
max_dot(direction: Point) -> int
```

最大の内積値を返します。空の入力が与えられた場合は ValueError が発生します。

### `DynamicConvexHull.locate`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2558)

```python
locate(p: Point) -> int
```

contains_point_in_polygon と同じ外側/境界/内側コードを返します。

### `DynamicConvexHull.hull`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2583)

```python
hull() -> list[Point]
```

共線点を除いた凸包の頂点を、辞書順最小の頂点から反時計回りに列挙します。

**時間計算量** — 凸包の頂点数を h として O(min(n, h log(n + 1)))。

### `DynamicConvexHull.__len__`

[DynamicConvexHull のメソッド](#dynamicconvexhull-メソッド) · [ソース](../integer.py#L2512)

```python
__len__() -> int
```
