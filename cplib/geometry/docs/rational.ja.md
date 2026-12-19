<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.geometry.rational

[English](rational.md)

[パッケージガイド](../README.ja.md) · [ソース](../rational.py)

[`Point`](#point) · [`argsort`](#argsort) · [`convex_hull`](#convex_hull) · [`Circle`](#circle) · [`circumcircle`](#circumcircle) · [`minimum_enclosing_circle`](#minimum_enclosing_circle) · [`AffineTransform`](#affinetransform) · [`Line`](#line) · [`Segment`](#segment) · [`orient`](#orient) · [`ccw`](#ccw) · [`is_parallel`](#is_parallel) · [`is_orthogonal`](#is_orthogonal) · [`is_convex_polygon`](#is_convex_polygon) · [`contains_point_in_polygon`](#contains_point_in_polygon) · [`contains_point_in_convex_polygon`](#contains_point_in_convex_polygon) · [`cross_point`](#cross_point) · [`segment_intersection`](#segment_intersection) · [`projection`](#projection) · [`reflection`](#reflection) · [`squared_distance_lp`](#squared_distance_lp) · [`squared_distance_sp`](#squared_distance_sp) · [`squared_distance_ss`](#squared_distance_ss) · [`polygon_signed_area`](#polygon_signed_area) · [`polygon_area`](#polygon_area) · [`polygon_centroid`](#polygon_centroid) · [`convex_cut`](#convex_cut) · [`circle_relation`](#circle_relation) · [`convex_polygon_diameter`](#convex_polygon_diameter) · [`minkowski_sum`](#minkowski_sum) · [`convex_polygon_intersection`](#convex_polygon_intersection) · [`half_plane_intersection`](#half_plane_intersection) · [`squared_convex_polygon_distance`](#squared_convex_polygon_distance) · [`ConvexPolygon`](#convexpolygon) · [`squared_convex_polygon_width`](#squared_convex_polygon_width) · [`minimum_bounding_rectangle`](#minimum_bounding_rectangle)

## `Point`

[メソッド](#point-メソッド) · [ソース](../rational.py#L36) · [Library Checker · minimum_enclosing_circle](../../../test/library_checker/minimum_enclosing_circle.test.py) · [Library Checker · sort_points_by_argument.rational](../../../test/library_checker/sort_points_by_argument.rational.test.py) · [Library Checker · static_convex_hull.rational](../../../test/library_checker/static_convex_hull.rational.test.py)

有理数座標を持つ 2 次元点。

有理数座標を用いた 2D 空間上の点を表します。加算、減算、内積、外積などのベクトル演算をサポートします。座標値は有限値である必要があります。すべての演算は厳密な有理数演算を維持します。点を辞書のキーや集合の要素として使用する際に、座標を変更しないでください。

```python
Point(x: Rational | int, y: Rational | int)
```

指定された座標で点を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `Rational \| int` | X 座標（有理数または整数）。 |
| `y` | `Rational \| int` | Y 座標（有理数または整数）。 |

**構築時間** — 有理数の構築コストを除いて O(1)。

**計算量の記号**

計算量の上界は有理数演算の回数を表します。各演算のコストは整数のビット長と最大公約数による正規化に依存し、座標のビット数に対して一定ではありません。

| 属性 | 説明 |
| --- | --- |
| `x (Rational)` | 点の X 座標。 |
| `y (Rational)` | 点の Y 座標。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, Rational

p = Point(Rational(1, 2), 2)
q = Point(1, 1)
(p + q).x  # => Rational(3, 2)
(p @ q).sign()  # => -1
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
| [`__add__`](#point__add__) | ベクトルの和を返します。 | O(1) 回の有理数演算。 |
| [`__sub__`](#point__sub__) | ベクトルの差を返します。 | O(1) 回の有理数演算。 |
| [`__neg__`](#point__neg__) | 両方の座標を反転させた新しい点を返します。 | O(1) 回の有理数演算。 |
| [`__eq__`](#point__eq__) | 座標を正確に比較します。 | O(1) 回の有理数の比較。 |
| [`__mul__`](#point__mul__) | 内積を計算します。 | O(1) 回の有理数演算。 |
| [`__matmul__`](#point__matmul__) | 外積を計算します。 | O(1) 回の有理数演算。 |
| [`__lt__`](#point__lt__) | — | — |
| [`__hash__`](#point__hash__) | — | — |

### `Point.scale`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L89)

```python
scale(k: Rational | int) -> Point
```

ベクトルを k で乗算した結果を返します。

### `Point.norm2`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L93)

```python
norm2() -> Rational
```

ユークリッドノルムの二乗値を返します。

### `Point.is_zero`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L97)

```python
is_zero() -> bool
```

両方の座標がゼロになるかどうかを確認します。

### `Point.rotate90`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L101)

```python
rotate90() -> Point
```

反時計回りに 90 度回転します。

### `Point.sgn`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L196)

```python
sgn() -> int
```

偏角でのソートに使う点の符号・領域を取得します。

**戻り値**

``-1`` は x 軸より下の点、``0`` は非負の x 軸、それ以外の場合は ``1`` を返します。

**時間計算量** — O(1)

### `Point.dot`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L215)

```python
Point.dot(p1: 'Point', p2: 'Point') -> Rational
```

2 つの点の内積を計算します（静的メソッド）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 点の値。 |
| `p2` | `'Point'` | 点の値。 |

**戻り値** — 有理数としての正確な内積値。

**時間計算量** — O(1)

### `Point.cross`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L232)

```python
Point.cross(p1: 'Point', p2: 'Point') -> Rational
```

2 つの点の外積を計算します（静的メソッド）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 点の値。 |
| `p2` | `'Point'` | 点の値。 |

**戻り値** — 有理数としての正確な符号付き外積。

**時間計算量** — O(1)

### `Point.squared_distance`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L249)

```python
Point.squared_distance(p1: 'Point', p2: 'Point') -> Rational
```

2 点間の二乗距離を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 点の値。 |
| `p2` | `'Point'` | 点の値。 |

**戻り値** — 有理数として表された正確な二乗ユークリッド距離。

**時間計算量** — O(1)

### `Point.__repr__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L105)

```python
__repr__() -> str
```

### `Point.__add__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L108)

```python
__add__(other: 'Point') -> 'Point'
```

ベクトルの和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 足す点。 |

**戻り値** — 成分ごとの和を持つ新しい点。

**時間計算量** — O(1) 回の有理数演算。

### `Point.__sub__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L122)

```python
__sub__(other: 'Point') -> 'Point'
```

ベクトルの差を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 引く点。 |

**戻り値** — 成分ごとに差を取った新しい点。

**時間計算量** — O(1) 回の有理数演算。

### `Point.__neg__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L136)

```python
__neg__() -> 'Point'
```

両方の座標を反転させた新しい点を返します。

**戻り値** — 向きが反対のベクトル。

**時間計算量** — O(1) 回の有理数演算。

### `Point.__eq__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L147)

```python
__eq__(other: object) -> bool
```

座標を正確に比較します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較対象オブジェクト。 |

**戻り値** — 座標が等しいかどうか、または他の型の場合は NotImplemented を返します。

**時間計算量** — O(1) 回の有理数の比較。

### `Point.__mul__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L163)

```python
__mul__(other: 'Point') -> Rational
```

内積を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 2 つ目のベクトル。 |

**戻り値** — 有理数としての正確な内積値。

**時間計算量** — O(1) 回の有理数演算。

### `Point.__matmul__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L177)

```python
__matmul__(other: 'Point') -> Rational
```

外積を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 2 つ目のベクトル。 |

**戻り値** — 有理数としての正確な外積。

**時間計算量** — O(1) 回の有理数演算。

### `Point.__lt__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L191)

```python
__lt__(other: 'Point') -> bool
```

### `Point.__hash__`

[Point のメソッド](#point-メソッド) · [ソース](../rational.py#L211)

```python
__hash__() -> int
```

## `argsort`

[ソース](../rational.py#L268) · [Library Checker · sort_points_by_argument.rational](../../../test/library_checker/sort_points_by_argument.rational.test.py)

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
from cplib.geometry.rational import Point, argsort

a, b, c = Point(1, 0), Point(0, 1), Point(0, -1)
argsort([a, b, c]) == [c, a, b]  # => True
```

## `convex_hull`

[ソース](../rational.py#L309) · [Library Checker · static_convex_hull.rational](../../../test/library_checker/static_convex_hull.rational.test.py)

辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。

各座標について最初の添字を残します。入力が共線の場合、両端点を返します。keep_collinear を指定した場合は、異なるすべての点をソート順に返します。

```python
convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, convex_hull

points = [Point(0, 0), Point(1, 1), Point(4, 0), Point(0, 4)]
convex_hull(points)  # => [0, 2, 3]
```

## `Circle`

[メソッド](#circle-メソッド) · [ソース](../rational.py#L329)

中心座標と半径を有理数で指定する円。

内部的には半径の二乗を保存することで、厳密な有理数演算を実現しています。

```python
Circle(center: Point, radius: Rational | int)
```

中心点と半径を指定して円を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `center` | `Point` | 円の中心点。 |
| `radius` | `Rational \| int` | 円の半径（非負の値） |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 半径が負の場合。 |

**構築時間** — O(1) 回の有理数演算。

| 属性 | 説明 |
| --- | --- |
| `center (Point)` | 円の中心点。 |
| `radius_squared (Rational)` | 半径の二乗。 |

**注意点**

半径自体は保存しないため、包含判定や代数的な比較を平方根を導入せずに厳密に行えます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 半径が負の場合。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Circle, Point

circle = Circle(Point(0, 0), 2)
circle.contains(Point(1, 1))  # => True
```

### `Circle` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_squared_radius`](#circlefrom_squared_radius) | 中心点と二乗した半径から円を作成します。 | O(1) |
| [`contains`](#circlecontains) | 点が円の内側にあるか、円上にあるかを判定します。 | O(1) |
| [`on_circle`](#circleon_circle) | 点が円の境界上に正確に位置するかどうかを判定します。 | O(1) |
| [`__eq__`](#circle__eq__) | 2 つの円が等しいかどうかを確認します。 | — |
| [`__repr__`](#circle__repr__) | — | — |

### `Circle.from_squared_radius`

[Circle のメソッド](#circle-メソッド) · [ソース](../rational.py#L384)

```python
Circle.from_squared_radius(center: Point, radius_squared: Rational) -> 'Circle'
```

中心点と二乗した半径から円を作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `center` | `Point` | 円の中心点。 |
| `radius_squared` | `Rational` | 半径の二乗。 |

**戻り値** — 円のインスタンス。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | radius_squared が負の場合。 |

**時間計算量** — O(1)

### `Circle.contains`

[Circle のメソッド](#circle-メソッド) · [ソース](../rational.py#L408)

```python
contains(point: Point) -> bool
```

点が円の内側にあるか、円上にあるかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 確認すべき点。 |

**戻り値** — 点が円の内部または円周上にある場合は True を返します。

**時間計算量** — O(1)

### `Circle.on_circle`

[Circle のメソッド](#circle-メソッド) · [ソース](../rational.py#L425)

```python
on_circle(point: Point) -> bool
```

点が円の境界上に正確に位置するかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 確認すべき点。 |

**戻り値** — 点が円周上にある場合は True を返します。

**時間計算量** — O(1)

### `Circle.__eq__`

[Circle のメソッド](#circle-メソッド) · [ソース](../rational.py#L442)

```python
__eq__(other: object) -> bool
```

2 つの円が等しいかどうかを確認します。

### `Circle.__repr__`

[Circle のメソッド](#circle-メソッド) · [ソース](../rational.py#L448)

```python
__repr__() -> str
```

## `circumcircle`

[ソース](../rational.py#L452)

1～3 点の外接円を計算します。

共線でない 3 点の場合は、それらを通る唯一の外接円です。1 点の場合は半径 0 です。2 点の場合、または 3 点が共線の場合は、最も遠い 2 点を直径の両端とします。共線の場合、中間の点は円周上ではなく円の内部にあります。

```python
circumcircle(points: list[Point]) -> Circle
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 1～3 個の Point オブジェクトのリスト。 |

**戻り値** — 外接円を表す Circle オブジェクト。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が指定されていない場合、または 3 点を超える点が与えられた場合。 |

**注意点**

- 1 点の場合：その点を中心とする半径 0 の円を返します。
- 2 点の場合：その 2 点を直径の両端とする円を返します。
- 3 点の場合：3 点を通る唯一の円を返します（共線の場合は最も遠い 2 点を直径の両端とします）。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, circumcircle

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
circumcircle(triangle).radius_squared  # => Rational(25, 4)
```

## `minimum_enclosing_circle`

[ソース](../rational.py#L522) · [Library Checker · minimum_enclosing_circle](../../../test/library_checker/minimum_enclosing_circle.test.py)

空でない点集合を覆う最小の円を厳密に求めて返します。

境界点を特定するには circle.on_circle(p) を使用してください。空の入力は ValueError を発生させます。

```python
minimum_enclosing_circle(points: list[Point]) -> Circle
```

**時間計算量** — 期待 O(n)、最悪 O(n**3)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, minimum_enclosing_circle

circle = minimum_enclosing_circle([Point(0, 0), Point(4, 0), Point(2, 1)])
circle.center == Point(2, 0) and circle.on_circle(Point(4, 0))  # => True
```

## `AffineTransform`

[メソッド](#affinetransform-メソッド) · [ソース](../rational.py#L544)

座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。

既定では恒等変換です。@ で変換を合成し、右側の変換を先に適用します。

```python
AffineTransform(
    a: Rational | int = 1,
    b: Rational | int = 0,
    c: Rational | int = 0,
    d: Rational | int = 1,
    tx: Rational | int = 0,
    ty: Rational | int = 0,
)
```

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import AffineTransform, Point

move = AffineTransform.translation(3, 1) @ AffineTransform.rotation90()
move(Point(2, 1)) == Point(2, 3)  # => True
```

### `AffineTransform` メソッド

| メンバー | 概要 |
| --- | --- |
| [`apply_vector`](#affinetransformapply_vector) | 平行移動を適用せずに変位を変換します。 |
| [`inverse`](#affinetransforminverse) | 逆変換を返します。 |
| [`translation`](#affinetransformtranslation) | (dx, dy) だけ平行移動します。 |
| [`scaling`](#affinetransformscaling) | 原点を中心にスケーリングします。sy が省略された場合は均一に拡大縮小します。 |
| [`rotation90`](#affinetransformrotation90) | 原点を中心に、指定された回数の反時計回りの 4 分の 1 回転を行います。 |
| [`determinant`](#affinetransformdeterminant) | 面積に掛かる符号付きの倍率を返します。 |
| [`__call__`](#affinetransform__call__) | 平行移動を含む変換を点に適用します。 |
| [`__matmul__`](#affinetransform__matmul__) | 写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。 |

### `AffineTransform.apply_vector`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../rational.py#L568)

```python
apply_vector(v: Coordinates[Rational | int]) -> Point
```

平行移動を適用せずに変位を変換します。

### `AffineTransform.inverse`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../rational.py#L572)

```python
inverse() -> AffineTransform
```

逆変換を返します。特異な写像の場合は ValueError が発生します。

### `AffineTransform.translation`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L445)

```python
AffineTransform.translation(dx: Rational | int, dy: Rational | int) -> Self
```

(dx, dy) だけ平行移動します。

### `AffineTransform.scaling`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L450)

```python
AffineTransform.scaling(sx: Rational | int, sy: Rational | int | None = None) -> Self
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
determinant() -> Rational
```

面積に掛かる符号付きの倍率を返します。

### `AffineTransform.__call__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../rational.py#L564)

```python
__call__(p: Coordinates[Rational | int]) -> Point
```

平行移動を含む変換を点に適用します。

### `AffineTransform.__matmul__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L464)

```python
__matmul__(other: Self) -> Self
```

写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。

## `Line`

[メソッド](#line-メソッド) · [ソース](../rational.py#L587)

異なる 2 点を通る有向直線。

```python
Line(start: Point, end: Point)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point

line = Line(Point(1, 2), Point(4, 6))
line.direction() == Point(3, 4)  # => True
```

### `Line` メソッド

| メンバー | 概要 |
| --- | --- |
| [`direction`](#linedirection) | 終点から始点を引いたベクトルを返します。 |

### `Line.direction`

[Line のメソッド](#line-メソッド) · [ソース](../rational.py#L606)

```python
direction() -> Point
```

終点から始点を引いたベクトルを返します。

## `Segment`

[メソッド](#segment-メソッド) · [ソース](../rational.py#L611)

両端を含む線分。両端点が一致する場合、単一の点として扱う。

```python
Segment(start: Point, end: Point)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, Segment

Segment(Point(0, 0), Point(2, 0)).contains(Point(1, 0))  # => True
```

### `Segment` メソッド

| メンバー | 概要 |
| --- | --- |
| [`direction`](#segmentdirection) | 終点から始点を引いたベクトルを返します。 |
| [`slope`](#segmentslope) | 垂直線分の符号付き無限大値。 |
| [`contains`](#segmentcontains) | 点が両端を含む線分上にあるかどうかを判定します。 |
| [`intersects`](#segmentintersects) | 2 つの閉じた線分が交差するかどうかを判定します。 |

### `Segment.direction`

[Segment のメソッド](#segment-メソッド) · [ソース](../rational.py#L627)

```python
direction() -> Point
```

終点から始点を引いたベクトルを返します。

### `Segment.slope`

[Segment のメソッド](#segment-メソッド) · [ソース](../rational.py#L632)

```python
slope: Rational
```

垂直な線分では符号付き無限大。1 点の場合は ValueError が発生します。

### `Segment.contains`

[Segment のメソッド](#segment-メソッド) · [ソース](../rational.py#L637)

```python
contains(point: Point) -> bool
```

点が両端を含む線分上にあるかどうかを判定します。

### `Segment.intersects`

[Segment のメソッド](#segment-メソッド) · [ソース](../rational.py#L641)

```python
intersects(other: Segment) -> bool
```

2 つの閉じた線分が交差するかどうかを判定します。

## `orient`

[ソース](../rational.py#L646)

左方向の場合は+1、右方向の場合は-1、直線上の場合は 0 を返します。

```python
orient(a: Point, b: Point, c: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, orient

orient(Point(0, 0), Point(2, 0), Point(0, 2))  # => 1
```

## `ccw`

[ソース](../rational.py#L668)

a から b に向かって左折か右折かを判定します。同一直線上の場合は a の手前、線分上、b の先のいずれかに分類します。

```python
ccw(a: Point, b: Point, c: Point) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import ONLINE_FRONT, Point, ccw

ccw(Point(0, 0), Point(2, 0), Point(3, 0)) == ONLINE_FRONT  # => True
```

## `is_parallel`

[ソース](../rational.py#L687)

方向ベクトルの外積がゼロかどうかをテストします。

```python
is_parallel(a: Line | Segment, b: Line | Segment) -> bool
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, is_parallel

axis = Line(Point(0, 0), Point(1, 0))
is_parallel(axis, Line(Point(0, 2), Point(3, 2)))  # => True
```

## `is_orthogonal`

[ソース](../rational.py#L701)

方向ベクトルの内積がゼロかどうかを判定します。

```python
is_orthogonal(a: Line | Segment, b: Line | Segment) -> bool
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, is_orthogonal

axis = Line(Point(0, 0), Point(1, 0))
is_orthogonal(axis, Line(Point(1, 0), Point(1, 2)))  # => True
```

## `is_convex_polygon`

[ソース](../rational.py#L730)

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
from cplib.geometry.rational import Point, is_convex_polygon

is_convex_polygon([Point(0, 0), Point(2, 0), Point(0, 2)])  # => True
```

## `contains_point_in_polygon`

[ソース](../rational.py#L748)

点を外部（0）、境界上（1）、内部（2）に分類します。

```python
contains_point_in_polygon(points: list[Point], point: Point) -> int
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import POINT_INSIDE_POLYGON, Point, contains_point_in_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_polygon(triangle, Point(1, 1)) == POINT_INSIDE_POLYGON  # => True
```

## `contains_point_in_convex_polygon`

[ソース](../rational.py#L770)

点を外部（0）、境界上（1）、内部（2）に分類します。

厳密に凸な多角形の頂点を時計回りまたは反時計回りに指定します。末尾に始点を重ねないでください。頂点数が 0、1、2 の凸包も扱えます。

```python
contains_point_in_convex_polygon(points: list[Point], point: Point) -> int
```

**時間計算量** — O(log n)

**使用例**

```python
from cplib.geometry.rational import POINT_ON_POLYGON, Point, contains_point_in_convex_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_convex_polygon(triangle, Point(2, 0)) == POINT_ON_POLYGON  # => True
```

## `cross_point`

[ソース](../rational.py#L787)

2 つの線分を延長した直線の一意な交点を返します。

```python
cross_point(first: Line | Segment, second: Line | Segment) -> Point
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, cross_point

axis = Line(Point(0, 0), Point(1, 0))
vertical = Line(Point(2, 1), Point(2, 2))
cross_point(axis, vertical) == Point(2, 0)  # => True
```

## `segment_intersection`

[ソース](../rational.py#L806)

交点が 1 つならその点、線分が重なるなら両端を辞書順に並べた閉線分、交わらなければ None を返します。

```python
segment_intersection(first: Segment, second: Segment) -> Point | Segment | None
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, Segment, segment_intersection

base = Segment(Point(0, 0), Point(2, 0))
vertical = Segment(Point(1, -1), Point(1, 1))
segment_intersection(base, vertical) == Point(1, 0)  # => True
```

## `projection`

[ソース](../rational.py#L828)

線分を延長した直線に射影します。線分の両端点は異なる必要があります。

```python
projection(line: Line | Segment, point: Point) -> Point
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, projection

axis = Line(Point(0, 0), Point(1, 0))
projection(axis, Point(2, 3)) == Point(2, 0)  # => True
```

## `reflection`

[ソース](../rational.py#L845)

線分を延長した直線を軸として、点を鏡映します。

```python
reflection(line: Line | Segment, point: Point) -> Point
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, reflection

axis = Line(Point(0, 0), Point(1, 0))
reflection(axis, Point(2, 3)) == Point(2, -3)  # => True
```

## `squared_distance_lp`

[ソース](../rational.py#L859)

点から線分を延長した直線までの距離の二乗を返します。

```python
squared_distance_lp(line: Line | Segment, point: Point) -> Rational
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Line, Point, squared_distance_lp

axis = Line(Point(0, 0), Point(1, 0))
squared_distance_lp(axis, Point(1, 3))  # => Rational(9, 1)
```

## `squared_distance_sp`

[ソース](../rational.py#L877)

両端を含む線分から点までの二乗距離を返します。

```python
squared_distance_sp(segment: Segment, point: Point) -> Rational
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, Segment, squared_distance_sp

base = Segment(Point(0, 0), Point(2, 0))
squared_distance_sp(base, Point(5, 4))  # => Rational(25, 1)
```

## `squared_distance_ss`

[ソース](../rational.py#L896)

両端を含む 2 本の線分間の距離の二乗を計算します。

```python
squared_distance_ss(a: Segment, b: Segment) -> Rational
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Point, Segment, squared_distance_ss

base = Segment(Point(0, 0), Point(2, 0))
squared_distance_ss(base, Segment(Point(0, 2), Point(2, 2)))  # => Rational(4, 1)
```

## `polygon_signed_area`

[ソース](../rational.py#L913)

反時計回りの場合に正の値を返す、符号付き面積を計算します。

```python
polygon_signed_area(points: list[Point]) -> Rational
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, polygon_signed_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_signed_area(triangle[::-1])  # => Rational(-6, 1)
```

## `polygon_area`

[ソース](../rational.py#L930) · [AOJ · CGL_4_C.half_plane](../../../test/aoj/CGL_4_C.half_plane.test.py)

単純な多角形の面積を計算します。

```python
polygon_area(points: list[Point]) -> Rational
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_area(triangle)  # => Rational(6, 1)
```

## `polygon_centroid`

[ソース](../rational.py#L944)

面積が 0 でない単純多角形の面積重心を返します。

```python
polygon_centroid(points: list[Point]) -> Point
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, polygon_centroid

points = [Point(0, 0), Point(3, 0), Point(0, 6)]
polygon_centroid(points) == Point(1, 2)  # => True
```

## `convex_cut`

[ソース](../rational.py#L967)

凸多角形を有向直線の左側の閉半平面で切り取ります。

```python
convex_cut(points: list[Point], line: Line | Segment) -> list[Point]
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Line, Point, convex_cut, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
line = Line(Point(2, 1), Point(2, 0))  # Keep x >= 2.
polygon_area(convex_cut(triangle, line))  # => Rational(3, 2)
```

## `circle_relation`

[ソース](../rational.py#L1000)

包含なら 0、内接・外接ならそれぞれ 1・3、交差なら 2、離れていれば 4 を返します。

同心円は 0 を返します。点と円の接触で内接と外接が重なる場合は外接を優先します。

```python
circle_relation(a: Circle, b: Circle) -> int
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.rational import Circle, Point, circle_relation

circle = Circle(Point(0, 0), 1)
circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency  => 3
```

## `convex_polygon_diameter`

[ソース](../rational.py#L1026)

空でない凸多角形について、2 つの元の添字とその二乗距離を返します。

時計回りと反時計回りの両方に対応し、連続する重複点や同一直線上の辺も許容します。

```python
convex_polygon_diameter(points: list[Point]) -> tuple[int, int, Rational]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, convex_polygon_diameter

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
i, j, distance2 = convex_polygon_diameter(triangle)
sorted((i, j)), distance2  # => ([1, 2], Rational(25, 1))
```

## `minkowski_sum`

[ソース](../rational.py#L1063)

凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。

どちらも周に沿って頂点を並べた凸多角形とします。向きは任意で、辺上の点を含められます。点、線分、空集合も扱えます。

```python
minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.rational import Point, minkowski_sum

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
hull = minkowski_sum(triangle, triangle)
len(hull), Point(8, 0) in hull  # => (3, True)
```

## `convex_polygon_intersection`

[ソース](../rational.py#L1125)

境界を含む 2 つの凸多角形の共通部分を線形時間で求めます。

頂点を時計回りまたは反時計回りに指定してください。点、線分、空集合、末尾に始点を重ねた頂点列も扱えます。共線点を除いた境界を、辞書順最小の頂点から最初の多角形と同じ向きに返します。

```python
convex_polygon_intersection(first: list[Point], second: list[Point]) -> list[Point]
```

**時間計算量** — O(n + m) の有理演算

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.rational import Point, convex_polygon_intersection, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
inner = [Point(0, 0), Point(1, 0), Point(0, 2)]
polygon_area(convex_polygon_intersection(triangle, inner))  # => Rational(1, 1)
```

## `half_plane_intersection`

[ソース](../rational.py#L1193)

各有向直線の左側の閉半平面の共通部分を求めます。

辞書順最小の頂点から反時計回りに、辺の途中の点を除いた頂点列を返します。共通部分が空なら []、点なら 1 点、線分なら両端の 2 点、非有界なら None を返します。長方形の内部に制限するには、その 4 辺を反時計回りに追加します。

```python
half_plane_intersection(lines: list[Line]) -> list[Point] | None
```

**時間計算量** — O(n log n) の有理数演算

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Line, Point, half_plane_intersection

a, b, c = Point(0, 0), Point(4, 0), Point(0, 3)
region = half_plane_intersection([Line(a, b), Line(b, c), Line(c, a)])
len(region)  # => 3
```

## `squared_convex_polygon_distance`

[ソース](../rational.py#L1272)

2 つの閉じた凸多角形間の正確な二乗最小距離を返します。

頂点を周回順に指定してください。点と線分も扱えます。空の入力では ValueError が発生します。多角形が交差または包含関係にある場合は 0 を返します。

```python
squared_convex_polygon_distance(first: list[Point], second: list[Point]) -> Rational
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.rational import Point, squared_convex_polygon_distance

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
other = [Point(6, 0), Point(8, 0), Point(6, 2)]
squared_convex_polygon_distance(triangle, other)  # => Rational(4, 1)
```

## `ConvexPolygon`

[メソッド](#convexpolygon-メソッド) · [ソース](../rational.py#L1299)

接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。

空でない頂点列を時計回りまたは反時計回りに指定し、末尾に始点を重ねないでください。添字は入力に対するものです。構築には O(n)、クエリには O(log n) 時間かかります。

```python
ConvexPolygon(points: list[Point])
```

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import ConvexPolygon, Point

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon = ConvexPolygon(triangle)
polygon.max_dot(Point(1, 1))  # => Rational(4, 1)
```

### `ConvexPolygon` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`max_dot_index`](#convexpolygonmax_dot_index) | 方向ベクトルとの内積を最大化する添字を 1 つ返す。 | — |
| [`max_dot`](#convexpolygonmax_dot) | 指定方向との内積の最大値を返します。 | — |
| [`line_intersection`](#convexpolygonline_intersection) | 共通部分の端点を、直線の向きに沿って並べて返します。 | O(log n) |
| [`tangents`](#convexpolygontangents) | 外部の点から引いた接線の接点の頂点添字を (left, right) の順に返します。 | O(log n) |

### `ConvexPolygon.max_dot_index`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../rational.py#L1321)

```python
max_dot_index(direction: Point) -> int
```

方向ベクトルとの内積を最大化する添字を 1 つ返す。

### `ConvexPolygon.max_dot`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../rational.py#L1325)

```python
max_dot(direction: Point) -> Rational
```

指定方向との内積の最大値を返します。

### `ConvexPolygon.line_intersection`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../rational.py#L1329)

```python
line_intersection(line: Line) -> list[Point]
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

[ソース](../rational.py#L1343)

循環順序で非空の凸多角形の最小二乗幅を返します。

点と線分の幅はゼロです。

```python
squared_convex_polygon_width(points: list[Point]) -> Rational
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, squared_convex_polygon_width

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
squared_convex_polygon_width(triangle)  # => Rational(144, 25)
```

## `minimum_bounding_rectangle`

[ソース](../rational.py#L1366)

凸多角形を囲む最小面積の長方形の反時計回りの角を返します。

頂点を時計回りまたは反時計回りに指定してください。空集合、1 点、または共線の入力では、異なる端点を辞書順に返します。

```python
minimum_bounding_rectangle(points: list[Point]) -> list[Point]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.rational import Point, minimum_bounding_rectangle

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
len(minimum_bounding_rectangle(triangle))  # => 4
```
