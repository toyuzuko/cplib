<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.geometry.floating

[English](floating.md)

[パッケージガイド](../README.ja.md) · [ソース](../floating.py)

[`set_eps`](#set_eps) · [`get_eps`](#get_eps) · [`sgn`](#sgn) · [`equals`](#equals) · [`Point`](#point) · [`AffineTransform`](#affinetransform) · [`Line`](#line) · [`Segment`](#segment) · [`Circle`](#circle) · [`dot`](#dot) · [`cross`](#cross) · [`norm2`](#norm2) · [`abs`](#abs) · [`orient`](#orient) · [`ccw`](#ccw) · [`is_parallel`](#is_parallel) · [`is_orthogonal`](#is_orthogonal) · [`projection`](#projection) · [`reflection`](#reflection) · [`intersect`](#intersect) · [`cross_point`](#cross_point) · [`distance_pp`](#distance_pp) · [`distance_lp`](#distance_lp) · [`distance_sp`](#distance_sp) · [`distance_ss`](#distance_ss) · [`distance`](#distance) · [`circle_relation`](#circle_relation) · [`triangle_incircle`](#triangle_incircle) · [`triangle_circumcircle`](#triangle_circumcircle) · [`intersect_circle_line`](#intersect_circle_line) · [`intersect_circle_segment`](#intersect_circle_segment) · [`circle_line_cross_points`](#circle_line_cross_points) · [`circle_circle_cross_points`](#circle_circle_cross_points) · [`tangent_points_from_point`](#tangent_points_from_point) · [`common_tangent_points`](#common_tangent_points) · [`polygon_signed_area`](#polygon_signed_area) · [`polygon_area`](#polygon_area) · [`is_convex_polygon`](#is_convex_polygon) · [`contains_point_in_polygon`](#contains_point_in_polygon) · [`contains_point_in_convex_polygon`](#contains_point_in_convex_polygon) · [`convex_hull`](#convex_hull) · [`convex_polygon_diameter`](#convex_polygon_diameter) · [`convex_cut`](#convex_cut) · [`closest_pair_distance`](#closest_pair_distance) · [`minimum_enclosing_circle`](#minimum_enclosing_circle) · [`circle_circle_intersection_area`](#circle_circle_intersection_area) · [`circle_polygon_intersection_area`](#circle_polygon_intersection_area) · [`koch_curve_points`](#koch_curve_points) · [`argsort`](#argsort) · [`signed_angle`](#signed_angle) · [`angle`](#angle) · [`segment_intersection`](#segment_intersection) · [`distance_ll`](#distance_ll) · [`distance_ls`](#distance_ls) · [`circle_segment_cross_points`](#circle_segment_cross_points) · [`polygon_perimeter`](#polygon_perimeter) · [`polygon_centroid`](#polygon_centroid) · [`minkowski_sum`](#minkowski_sum) · [`convex_polygon_intersection`](#convex_polygon_intersection) · [`half_plane_intersection`](#half_plane_intersection) · [`convex_polygon_distance`](#convex_polygon_distance) · [`ConvexPolygon`](#convexpolygon) · [`convex_polygon_width`](#convex_polygon_width) · [`minimum_bounding_rectangle`](#minimum_bounding_rectangle) · [`circle_union_area`](#circle_union_area)

## `set_eps`

[ソース](../floating.py#L47)

浮動小数点版のモジュールで共通の許容誤差を設定します。

```python
set_eps(eps: float) -> None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `eps` | `float` | 有限で非負の絶対許容誤差。0 を指定するとスカラー値を厳密に比較します。点や境界の判定には距離を使います。点の向きや半直線との交差判定に使う符号は、実際に格納された座標から求めます。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | eps が負の値または非有限数の場合。設定値は変更されません。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import get_eps, set_eps, sgn

previous = get_eps()
set_eps(1e-6)
sgn(1e-7)  # => 0
set_eps(previous)
```

## `get_eps`

[ソース](../floating.py#L79)

モジュールで現在使われている浮動小数点演算の許容誤差を返します。

```python
get_eps() -> float
```

**戻り値** — 現在の許容誤差。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import equals, get_eps

equals(0.0, get_eps() / 2)  # => True
```

## `sgn`

[ソース](../floating.py#L101) · [AOJ · CGL_7_B](../../../test/aoj/CGL_7_B.test.py) · [AOJ · CGL_7_C](../../../test/aoj/CGL_7_C.test.py) · [AOJ · CGL_7_F](../../../test/aoj/CGL_7_F.test.py)

許容誤差を考慮して ``x`` の符号を返します。

```python
sgn(x: float, eps: float | None = None) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `float` | 分類対象の値。符号付き無限大は許容されますが、NaN（非数）は許可されません。 |
| `eps` | `float \| None` | 有限かつ非負の許容誤差。指定しない場合は既定値 ``EPS`` が使用されます。 |

**戻り値** — x > eps なら 1、x < -eps なら -1、-eps <= x <= eps なら 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が NaN の場合、または指定された許容値 eps が負の値または非有限値の場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import sgn

sgn(1e-12, eps=1e-10)  # => 0
sgn(-2.0, eps=1e-10)  # => -1
```

## `equals`

[ソース](../floating.py#L139)

許容誤差内で 2 つの浮動小数点数が等しいかどうかを判定します。

```python
equals(a: float, b: float, eps: float | None = None) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `float` | 1 つ目の値。 |
| `b` | `float` | 2 つ目の値。 |
| `eps` | `float \| None` | 有限かつ非負の許容誤差。指定しない場合は既定値 ``EPS`` が使用されます。 |

**戻り値**

a と b が等しいか、差が eps 以下なら True を返します。同じ符号の無限大は等しいと判定します。NaN はどの値とも等しくないと判定します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 指定された eps 値が負数または非有限値の場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import equals

equals(1.0, 1.0 + 1e-12, eps=1e-10)  # => True
```

## `Point`

[メソッド](#point-メソッド) · [ソース](../floating.py#L171)

浮動小数点座標を持つ 2 次元点またはベクトル。

```python
Point(x: float, y: float)
```

<details><summary>問題の解答例 (25)</summary>

- [AOJ · ALDS1_5_C](../../../test/aoj/ALDS1_5_C.test.py)
- [AOJ · CGL_1_A](../../../test/aoj/CGL_1_A.test.py)
- [AOJ · CGL_1_B](../../../test/aoj/CGL_1_B.test.py)
- [AOJ · CGL_1_C](../../../test/aoj/CGL_1_C.test.py)
- [AOJ · CGL_2_A](../../../test/aoj/CGL_2_A.test.py)
- [AOJ · CGL_2_B](../../../test/aoj/CGL_2_B.test.py)
- [AOJ · CGL_2_C](../../../test/aoj/CGL_2_C.test.py)
- [AOJ · CGL_2_D](../../../test/aoj/CGL_2_D.test.py)
- [AOJ · CGL_3_A](../../../test/aoj/CGL_3_A.test.py)
- [AOJ · CGL_3_B](../../../test/aoj/CGL_3_B.test.py)
- [AOJ · CGL_3_C](../../../test/aoj/CGL_3_C.test.py)
- [AOJ · CGL_4_B](../../../test/aoj/CGL_4_B.test.py)
- [AOJ · CGL_4_C](../../../test/aoj/CGL_4_C.test.py)
- [AOJ · CGL_5_A](../../../test/aoj/CGL_5_A.test.py)
- [AOJ · CGL_5_B](../../../test/aoj/CGL_5_B.test.py)
- [AOJ · CGL_7_A](../../../test/aoj/CGL_7_A.test.py)
- [AOJ · CGL_7_B](../../../test/aoj/CGL_7_B.test.py)
- [AOJ · CGL_7_C](../../../test/aoj/CGL_7_C.test.py)
- [AOJ · CGL_7_D](../../../test/aoj/CGL_7_D.test.py)
- [AOJ · CGL_7_E](../../../test/aoj/CGL_7_E.test.py)
- [AOJ · CGL_7_F](../../../test/aoj/CGL_7_F.test.py)
- [AOJ · CGL_7_G](../../../test/aoj/CGL_7_G.test.py)
- [AOJ · CGL_7_H](../../../test/aoj/CGL_7_H.test.py)
- [AOJ · CGL_7_I.union](../../../test/aoj/CGL_7_I.union.test.py)
- [AOJ · CGL_7_I](../../../test/aoj/CGL_7_I.test.py)

</details>

点を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `float` | X 座標。 |
| `y` | `float` | Y 座標。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `x` | 幾何学的アルゴリズムで使用する有限の x 座標値。 |
| `y` | 幾何学的アルゴリズムで使用する有限の y 座標値。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point

p = Point(1.0, 2.0)
q = Point(3.0, 4.0)
p * q  # => 11.0
p @ q  # => -2.0
```

### `Point` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`rotate`](#pointrotate) | theta ラジアンだけ反時計回りに回転します。 | — |
| [`rotate90`](#pointrotate90) | 反時計回りに 90 度回転します。 | — |
| [`normalized`](#pointnormalized) | 単位ベクトルを返します。 | — |
| [`arg`](#pointarg) | 偏角を (-pi, pi] の範囲で返します。原点の偏角は 0 とします。 | — |
| [`scale`](#pointscale) | スカラー倍されたこのベクトルを返します。 | O(1) |
| [`norm2`](#pointnorm2) | ユークリッドノルムの二乗値を返します。 | O(1) |
| [`abs`](#pointabs) | ユークリッドノルムを返します。 | O(1) |
| [`dot`](#pointdot) | 2 つのベクトルの内積を返します。 | O(1) |
| [`cross`](#pointcross) | 2 つのベクトルの外積を返します。 | O(1) |
| [`squared_distance`](#pointsquared_distance) | 2 つの点間の距離の二乗を返します。 | O(1) |
| [`__add__`](#point__add__) | ベクトル加算の結果を返します。 | — |
| [`__sub__`](#point__sub__) | ベクトル減算の結果を返します。 | — |
| [`__neg__`](#point__neg__) | 符号を反転したベクトルを返します。 | — |
| [`__eq__`](#point__eq__) | ``EPS`` の許容誤差で 2 点が等しいかどうかを判定します。 | — |
| [`__lt__`](#point__lt__) | 浮動小数点数の厳密な順序に基づいて辞書順比較を行います。 | — |
| [`__mul__`](#point__mul__) | 内積を返します。 | — |
| [`__matmul__`](#point__matmul__) | 外積を返します。 | — |
| [`__repr__`](#point__repr__) | — | — |

### `Point.rotate`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L292)

```python
rotate(theta: float) -> Point
```

theta ラジアンだけ反時計回りに回転します。

### `Point.rotate90`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L297)

```python
rotate90() -> Point
```

反時計回りに 90 度回転します。

### `Point.normalized`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L301)

```python
normalized() -> Point
```

単位ベクトルを返します。ゼロベクトルには方向がありません。

### `Point.arg`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L308)

```python
arg() -> float
```

偏角を (-pi, pi] の範囲で返します。原点の偏角は 0 とします。

### `Point.scale`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L314)

```python
scale(k: float) -> 'Point'
```

スカラー倍されたこのベクトルを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `float` | スカラー乗数。 |

**戻り値** — 拡大縮小されたベクトル。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.norm2`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L331)

```python
norm2() -> float
```

ユークリッドノルムの二乗値を返します。

**戻り値** — ノルムの二乗。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.abs`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L348)

```python
abs() -> float
```

ユークリッドノルムを返します。

**戻り値** — ユークリッドノルム。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.dot`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L366)

```python
Point.dot(p1: 'Point', p2: 'Point') -> float
```

2 つのベクトルの内積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 つ目のベクトル。 |
| `p2` | `'Point'` | 2 つ目のベクトル。 |

**戻り値** — 内積。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.cross`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L385)

```python
Point.cross(p1: 'Point', p2: 'Point') -> float
```

2 つのベクトルの外積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 つ目のベクトル。 |
| `p2` | `'Point'` | 2 つ目のベクトル。 |

**戻り値** — 2 次元の符号付き外積。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.squared_distance`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L404)

```python
Point.squared_distance(p1: 'Point', p2: 'Point') -> float
```

2 つの点間の距離の二乗を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `'Point'` | 1 点目。 |
| `p2` | `'Point'` | 2 点目。 |

**戻り値** — ユークリッド距離の二乗。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `Point.__add__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L208)

```python
__add__(other: 'Point') -> 'Point'
```

ベクトル加算の結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 足す点。 |

**戻り値** — 2 つのベクトルの和。

### `Point.__sub__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L219)

```python
__sub__(other: 'Point') -> 'Point'
```

ベクトル減算の結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 引く点。 |

**戻り値** — 2 つのベクトルの差。

### `Point.__neg__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L230)

```python
__neg__() -> 'Point'
```

符号を反転したベクトルを返します。

**戻り値** — 向きを反転したベクトル。

### `Point.__eq__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L241)

```python
__eq__(other: object) -> bool
```

``EPS`` の許容誤差で 2 点が等しいかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較対象オブジェクト。 |

**戻り値** — 許容誤差内で両方の座標が等しい場合は True を返します。

### `Point.__lt__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L254)

```python
__lt__(other: 'Point') -> bool
```

浮動小数点数の厳密な順序に基づいて辞書順比較を行います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 比較対象とする点。 |

**戻り値** — この点が辞書順で小さい場合は True を返します。

### `Point.__mul__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L267)

```python
__mul__(other: 'Point') -> float
```

内積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 乗算するベクトル。 |

**戻り値** — 内積。

### `Point.__matmul__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L278)

```python
__matmul__(other: 'Point') -> float
```

外積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'Point'` | 乗算するベクトル。 |

**戻り値** — 2 次元の符号付き外積。

### `Point.__repr__`

[Point のメソッド](#point-メソッド) · [ソース](../floating.py#L289)

```python
__repr__() -> str
```

## `AffineTransform`

[メソッド](#affinetransform-メソッド) · [ソース](../floating.py#L423)

座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。

既定では恒等変換です。@ で変換を合成し、右側の変換を先に適用します。

```python
AffineTransform(
    a: float | int = 1,
    b: float | int = 0,
    c: float | int = 0,
    d: float | int = 1,
    tx: float | int = 0,
    ty: float | int = 0,
)
```

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import AffineTransform, Point

move = AffineTransform.translation(3, 1) @ AffineTransform.rotation90()
move(Point(2, 1)) == Point(2, 3)  # => True
```

### `AffineTransform` メソッド

| メンバー | 概要 |
| --- | --- |
| [`apply_vector`](#affinetransformapply_vector) | 平行移動を適用せずに変位を変換します。 |
| [`determinant`](#affinetransformdeterminant) | 2 つの積の差で生じる桁落ちを補正して、面積倍率を返します。 |
| [`inverse`](#affinetransforminverse) | 逆変換を返します。 |
| [`rotation`](#affinetransformrotation) | 原点を中心に angle ラジアンだけ反時計回りに回転します。 |
| [`translation`](#affinetransformtranslation) | (dx, dy) だけ平行移動します。 |
| [`scaling`](#affinetransformscaling) | 原点を中心にスケーリングします。sy が省略された場合は均一に拡大縮小します。 |
| [`rotation90`](#affinetransformrotation90) | 原点を中心に、指定された回数の反時計回りの 4 分の 1 回転を行います。 |
| [`__call__`](#affinetransform__call__) | 平行移動を含む変換を点に適用します。 |
| [`__matmul__`](#affinetransform__matmul__) | 写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。 |

### `AffineTransform.apply_vector`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../floating.py#L447)

```python
apply_vector(v: Coordinates[float]) -> Point
```

平行移動を適用せずに変位を変換します。

### `AffineTransform.determinant`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../floating.py#L451)

```python
determinant() -> float
```

2 つの積の差で生じる桁落ちを補正して、面積倍率を返します。

### `AffineTransform.inverse`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../floating.py#L459)

```python
inverse() -> AffineTransform
```

逆変換を返します。特異な写像の場合は ValueError が発生します。

### `AffineTransform.rotation`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../floating.py#L474)

```python
AffineTransform.rotation(angle: float) -> AffineTransform
```

原点を中心に angle ラジアンだけ反時計回りに回転します。

### `AffineTransform.translation`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L445)

```python
AffineTransform.translation(dx: float | int, dy: float | int) -> Self
```

(dx, dy) だけ平行移動します。

### `AffineTransform.scaling`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L450)

```python
AffineTransform.scaling(sx: float | int, sy: float | int | None = None) -> Self
```

原点を中心にスケーリングします。sy が省略された場合は均一に拡大縮小します。

### `AffineTransform.rotation90`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L455)

```python
AffineTransform.rotation90(turns: int = 1) -> Self
```

原点を中心に、指定された回数の反時計回りの 4 分の 1 回転を行います。

### `AffineTransform.__call__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../floating.py#L443)

```python
__call__(p: Coordinates[float]) -> Point
```

平行移動を含む変換を点に適用します。

### `AffineTransform.__matmul__`

[AffineTransform のメソッド](#affinetransform-メソッド) · [ソース](../_planar.py#L464)

```python
__matmul__(other: Self) -> Self
```

写像を合成します。(f @ g)(p) では g を先に、次に f を適用します。

## `Line`

[メソッド](#line-メソッド) · [ソース](../floating.py#L480) · [AOJ · CGL_1_A](../../../test/aoj/CGL_1_A.test.py) · [AOJ · CGL_1_B](../../../test/aoj/CGL_1_B.test.py) · [AOJ · CGL_4_C](../../../test/aoj/CGL_4_C.test.py) · [AOJ · CGL_7_D](../../../test/aoj/CGL_7_D.test.py)

2 点で表す有向直線。

```python
Line(start: Point, end: Point)
```

向きのある直線を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `Point` | 線上の最初の点。 |
| `end` | `Point` | 線上の 2 番目の点。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `start` | 線上の最初の点。 |
| `end` | 線上の 2 番目の点。 |

**注意点**

2 点の定める直線上での演算には、異なる 2 点が必要です。線分を表すサブクラスでは両端点が一致しても構いません。その場合は 1 点を表します。

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point

line = Line(Point(1, 2), Point(4, 6))
line.direction() == Point(3, 4)  # => True
```

### `Line` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`direction`](#linedirection) | 方向ベクトルを返します。 | O(1) |

### `Line.direction`

[Line のメソッド](#line-メソッド) · [ソース](../floating.py#L519)

```python
direction() -> Point
```

方向ベクトルを返します。

**戻り値** — ``end - start``.

**時間計算量** — O(1)

**空間計算量** — O(1)

## `Segment`

[メソッド](#segment-メソッド) · [ソース](../floating.py#L537) · [AOJ · CGL_2_A](../../../test/aoj/CGL_2_A.test.py) · [AOJ · CGL_2_B](../../../test/aoj/CGL_2_B.test.py) · [AOJ · CGL_2_C](../../../test/aoj/CGL_2_C.test.py) · [AOJ · CGL_2_D](../../../test/aoj/CGL_2_D.test.py)

2 つの端点で定義される線分。

```python
Segment(start: Point, end: Point)
```

| 属性 | 説明 |
| --- | --- |
| `start` | 1 つ目の端点。 |
| `end` | 2 つ目の端点。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment

Segment(Point(0, 0), Point(2, 0)).contains(Point(1, 0))  # => True
```

### `Segment` メソッド

[`Line`](#line) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`intersects`](#segmentintersects) | 他の閉じた線分との接触または交差の有無を判定します。 | — |
| [`contains`](#segmentcontains) | 点がこの線分上にあるかどうかを判定します。 | O(1) |

### `Segment.intersects`

[Segment のメソッド](#segment-メソッド) · [ソース](../floating.py#L552)

```python
intersects(other: Segment) -> bool
```

他の閉じた線分との接触または交差の有無を判定します。

### `Segment.contains`

[Segment のメソッド](#segment-メソッド) · [ソース](../floating.py#L556)

```python
contains(point: Point) -> bool
```

点がこの線分上にあるかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point` | `Point` | 判定対象の点。 |

**戻り値**

``EPS`` の許容誤差で点が線分上にある場合は True を返します。両端点が一致する場合は、``EPS`` を用いて各座標を比較します。

**時間計算量** — O(1)

**空間計算量** — O(1)

## `Circle`

[メソッド](#circle-メソッド) · [ソース](../floating.py#L577)

浮動小数点値の中心と半径を持つ円。

```python
Circle(center: Point, radius: float)
```

<details><summary>問題の解答例 (8)</summary>

- [AOJ · CGL_7_A](../../../test/aoj/CGL_7_A.test.py)
- [AOJ · CGL_7_D](../../../test/aoj/CGL_7_D.test.py)
- [AOJ · CGL_7_E](../../../test/aoj/CGL_7_E.test.py)
- [AOJ · CGL_7_F](../../../test/aoj/CGL_7_F.test.py)
- [AOJ · CGL_7_G](../../../test/aoj/CGL_7_G.test.py)
- [AOJ · CGL_7_H](../../../test/aoj/CGL_7_H.test.py)
- [AOJ · CGL_7_I.union](../../../test/aoj/CGL_7_I.union.test.py)
- [AOJ · CGL_7_I](../../../test/aoj/CGL_7_I.test.py)

</details>

円を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `center` | `Point` | 中心点。 |
| `radius` | `float` | 有限で非負の半径。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 半径が負の値または非有限数の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `center` | 中心点。 |
| `radius` | 半径。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point

circle = Circle(Point(0.0, 0.0), 2.0)
(circle.center.x, circle.radius)  # => (0.0, 2.0)
```

### `Circle` メソッド

| メンバー | 概要 |
| --- | --- |
| [`contains`](#circlecontains) | EPS の許容誤差で、閉円盤が点を含むかどうかを判定します。 |
| [`on_circle`](#circleon_circle) | EPS の許容誤差で、点が円周上にあるかどうかを判定します。 |

### `Circle.contains`

[Circle のメソッド](#circle-メソッド) · [ソース](../floating.py#L616)

```python
contains(point: Point) -> bool
```

EPS の許容誤差で、閉円盤が点を含むかどうかを判定します。

### `Circle.on_circle`

[Circle のメソッド](#circle-メソッド) · [ソース](../floating.py#L620)

```python
on_circle(point: Point) -> bool
```

EPS の許容誤差で、点が円周上にあるかどうかを判定します。

## `dot`

[ソース](../floating.py#L628)

2 つのベクトルの内積を返します。

```python
dot(p1: Point, p2: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `Point` | 1 つ目のベクトル。 |
| `p2` | `Point` | 2 つ目のベクトル。 |

**戻り値** — 内積。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, dot

dot(Point(1, 2), Point(3, 4))  # => 11.0
```

## `cross`

[ソース](../floating.py#L651)

2 つのベクトルの外積を返します。

```python
cross(p1: Point, p2: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p1` | `Point` | 1 つ目のベクトル。 |
| `p2` | `Point` | 2 つ目のベクトル。 |

**戻り値** — 2 次元の符号付き外積。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, cross

cross(Point(1, 2), Point(3, 4))  # => -2.0
```

## `norm2`

[ソース](../floating.py#L674)

ベクトルのユークリッドノルムの二乗値を返します。

```python
norm2(p: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `Point` | 入力ベクトル。 |

**戻り値** — ノルムの二乗。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, norm2

norm2(Point(3, 4))  # => 25.0
```

## `abs`

[ソース](../floating.py#L696)

ベクトルのユークリッドノルムを返します。

```python
abs(p: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `Point` | 入力ベクトル。 |

**戻り値** — ユークリッドノルム。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, abs

abs(Point(3, 4))  # => 5.0
```

## `orient`

[ソース](../floating.py#L718)

有限の二進浮動小数点座標に対し、EPS に依存せずに向きを表す符号を返します。

```python
orient(a: Point, b: Point, c: Point) -> int
```

**時間計算量** — 固定幅浮動小数点数入力の場合、O(1)

**使用例**

```python
from cplib.geometry.floating import Point, orient

orient(Point(0, 0), Point(2, 0), Point(0, 2))  # => 1
```

## `ccw`

[ソース](../floating.py#L754) · [AOJ · CGL_1_C](../../../test/aoj/CGL_1_C.test.py)

有向線分 ``a-b`` に対する点 ``c`` の位置関係を分類します。

```python
ccw(a: Point, b: Point, c: Point) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Point` | 線分の始点。 |
| `b` | `Point` | 線分の終点。 |
| `c` | `Point` | クエリの対象となる点。 |

**戻り値**

``COUNTER_CLOCKWISE``、``CLOCKWISE``、``ONLINE_BACK``、``ONLINE_FRONT``、``ON_SEGMENT`` のいずれか。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import ONLINE_FRONT, Point, ccw

ccw(Point(0, 0), Point(2, 0), Point(3, 0)) == ONLINE_FRONT  # => True
```

## `is_parallel`

[ソース](../floating.py#L784) · [AOJ · CGL_2_A](../../../test/aoj/CGL_2_A.test.py)

2 本の直線が平行かどうかを判定して返します。

```python
is_parallel(line1: LineLike, line2: LineLike) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line1` | `LineLike` | 1 本目の直線または線分。 |
| `line2` | `LineLike` | 2 本目の直線または線分。 |

**戻り値**

方向ベクトルの外積が EPS の許容誤差で 0 の場合に True を返します。方向ベクトルが零ベクトルの場合も True ですが、両端点が一致する場合に直線が定まるわけではありません。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, is_parallel

axis = Line(Point(0, 0), Point(1, 0))
is_parallel(axis, Line(Point(0, 2), Point(3, 2)))  # => True
```

## `is_orthogonal`

[ソース](../floating.py#L811) · [AOJ · CGL_2_A](../../../test/aoj/CGL_2_A.test.py)

2 本の直線が直交しているかどうかを判定します。

```python
is_orthogonal(line1: LineLike, line2: LineLike) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line1` | `LineLike` | 1 本目の直線または線分。 |
| `line2` | `LineLike` | 2 本目の直線または線分。 |

**戻り値**

方向ベクトルの内積が EPS の許容誤差で 0 の場合に True を返します。方向ベクトルが零ベクトルの場合も True ですが、両端点が一致する場合に直線が定まるわけではありません。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, is_orthogonal

axis = Line(Point(0, 0), Point(1, 0))
is_orthogonal(axis, Line(Point(1, 0), Point(1, 2)))  # => True
```

## `projection`

[ソース](../floating.py#L838) · [AOJ · CGL_1_A](../../../test/aoj/CGL_1_A.test.py)

点を直線に正射影した点を返します。

```python
projection(line: LineLike, point: Point) -> Point
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line` | `LineLike` | 目標となる直線または線分。無限直線として扱われます。 |
| `point` | `Point` | 射影する点。 |

**戻り値** — 直線上への射影点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``line`` の長さが 0 の場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, projection

axis = Line(Point(0, 0), Point(1, 0))
projection(axis, Point(2, 3)) == Point(2, 0)  # => True
```

## `reflection`

[ソース](../floating.py#L870) · [AOJ · CGL_1_B](../../../test/aoj/CGL_1_B.test.py)

直線に関して点を鏡映した位置を返します。

```python
reflection(line: LineLike, point: Point) -> Point
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line` | `LineLike` | 鏡映の基準となる直線または線分。無限直線として扱います。 |
| `point` | `Point` | 鏡映する点。 |

**戻り値** — 鏡映後の点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線を定める 2 点が一致する場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, reflection

axis = Line(Point(0, 0), Point(1, 0))
reflection(axis, Point(2, 3)) == Point(2, -3)  # => True
```

## `intersect`

[ソース](../floating.py#L898) · [AOJ · CGL_2_B](../../../test/aoj/CGL_2_B.test.py)

2 つの線分が交差するかどうかを判定します。

```python
intersect(segment1: Segment, segment2: Segment) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `segment1` | `Segment` | 1 本目の線分。 |
| `segment2` | `Segment` | 2 本目の線分。 |

**戻り値**

EPS の許容誤差で 2 つの線分に共通点がある場合は True を返します。端点を含み、長さ 0 の線分は点として扱います。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment, intersect

base = Segment(Point(0, 0), Point(2, 0))
intersect(base, Segment(Point(1, -1), Point(1, 1)))  # => True
```

## `cross_point`

[ソース](../floating.py#L931) · [AOJ · CGL_2_C](../../../test/aoj/CGL_2_C.test.py)

平行でない 2 直線の交点を求めます。

```python
cross_point(line1: LineLike, line2: LineLike) -> Point
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line1` | `LineLike` | 1 本目の直線または線分。 |
| `line2` | `LineLike` | 2 本目の直線または線分。 |

**戻り値** — それぞれの線分を延長した直線の交点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | それぞれの線分を延長した直線が平行な場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, cross_point

axis = Line(Point(0, 0), Point(1, 0))
vertical = Line(Point(2, 1), Point(2, 2))
cross_point(axis, vertical) == Point(2, 0)  # => True
```

## `distance_pp`

[ソース](../floating.py#L965)

2 つの点間の距離を返します。

```python
distance_pp(point1: Point, point2: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point1` | `Point` | 1 点目。 |
| `point2` | `Point` | 2 点目。 |

**戻り値** — ユークリッド距離。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, distance_pp

distance_pp(Point(0, 0), Point(3, 4))  # => 5.0
```

## `distance_lp`

[ソース](../floating.py#L988)

点と直線の間の距離を計算します。

```python
distance_lp(line: LineLike, point: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `line` | `LineLike` | 目標となる直線または線分。無限直線として扱われます。 |
| `point` | `Point` | クエリの対象となる点。 |

**戻り値** — 直線までのユークリッド距離。入力が線分なら、その線分を延長した直線までの距離です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線を定める 2 点が一致する場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, distance_lp

axis = Line(Point(0, 0), Point(1, 0))
distance_lp(axis, Point(1, 3))  # => 3.0
```

## `distance_sp`

[ソース](../floating.py#L1019)

点から線分までの距離を計算します。

```python
distance_sp(segment: Segment, point: Point) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `segment` | `Segment` | 対象の線分。 |
| `point` | `Point` | クエリの対象となる点。 |

**戻り値**

両端を含む線分までのユークリッド距離。一致する終点は単一の点として扱われます。投影は厳密な浮動小数点比較を用いて区間内に制限されるため、非常に短い区間は延長されません。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment, distance_sp

base = Segment(Point(0, 0), Point(2, 0))
distance_sp(base, Point(5, 4))  # => 5.0
```

## `distance_ss`

[ソース](../floating.py#L1062) · [AOJ · CGL_2_D](../../../test/aoj/CGL_2_D.test.py)

2 つの線分間の距離を返します。

```python
distance_ss(segment1: Segment, segment2: Segment) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `segment1` | `Segment` | 1 本目の線分。 |
| `segment2` | `Segment` | 2 本目の線分。 |

**戻り値**

線分間のユークリッド距離。intersect が EPS の許容誤差で交差すると判定した場合は 0 です。長さ 0 の線分も扱えます。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment, distance_ss

base = Segment(Point(0, 0), Point(2, 0))
distance_ss(base, Segment(Point(0, 2), Point(2, 2)))  # => 2.0
```

## `distance`

[ソース](../floating.py#L1094)

サポートされている幾何学オブジェクト間のユークリッド距離を返します。

```python
distance(obj1: Point | LineLike, obj2: Point | LineLike) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `obj1` | `Point \| LineLike` | 点、線、または線分。 |
| `obj2` | `Point \| LineLike` | 点、線、または線分。 |

**戻り値** — どちらの引数順序に対してもユークリッド距離を計算します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | Line 引数の両端点が一致する場合。長さ 0 の Segment 引数は点として扱えます。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment, distance

base = Segment(Point(0, 0), Point(2, 0))
distance(Point(5, 4), base)  # => 5.0
```

## `circle_relation`

[ソース](../floating.py#L1140) · [AOJ · CGL_7_A](../../../test/aoj/CGL_7_A.test.py)

2 つの円の位置関係を分類します。

```python
circle_relation(circle1: Circle, circle2: Circle) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle1` | `Circle` | 1 つ目の円。 |
| `circle2` | `Circle` | 2 つ目の円。 |

**戻り値**

離れていれば 4、外接なら 3、2 点で交われば 2、内接なら 1、一方が他方を含めば 0。同心円は一致する場合も含めて 0 です。それ以外の比較では距離に EPS を適用します。点と円の接触で外接と内接が重なる場合は 3 です。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, circle_relation

circle = Circle(Point(0, 0), 1)
circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency  => 3
```

## `triangle_incircle`

[ソース](../floating.py#L1187) · [AOJ · CGL_7_B](../../../test/aoj/CGL_7_B.test.py)

三角形の内接円を返します。

```python
triangle_incircle(a: Point, b: Point, c: Point) -> Circle
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Point` | 1 つ目の頂点。 |
| `b` | `Point` | 2 つ目の頂点。 |
| `c` | `Point` | 3 つ目の頂点。 |

**戻り値** — 内接円。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 三角形の計算された面積がゼロの場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, triangle_incircle

triangle_incircle(Point(0, 0), Point(4, 0), Point(0, 3)).radius  # => 1.0
```

## `triangle_circumcircle`

[ソース](../floating.py#L1227) · [AOJ · CGL_7_C](../../../test/aoj/CGL_7_C.test.py)

三角形の外接円を返します。

```python
triangle_circumcircle(a: Point, b: Point, c: Point) -> Circle
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Point` | 1 つ目の頂点。 |
| `b` | `Point` | 2 つ目の頂点。 |
| `c` | `Point` | 3 つ目の頂点。 |

**戻り値**

外接円。大きく平行移動した場合の桁落ちを抑えるため、座標の差から計算します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 三角形の計算された面積がゼロの場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, triangle_circumcircle

triangle_circumcircle(Point(0, 0), Point(4, 0), Point(0, 3)).radius  # => 2.5
```

## `intersect_circle_line`

[ソース](../floating.py#L1267)

円と無限に伸びる直線が交差するかどうかを判定します。

```python
intersect_circle_line(circle: Circle, line: LineLike) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle` | `Circle` | 判定対象の円。 |
| `line` | `LineLike` | 判定対象の直線。 |

**戻り値** — 円周と直線に共通点がある場合は True を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線を定める 2 点が一致する場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Line, Point, intersect_circle_line

circle = Circle(Point(0, 0), 1)
intersect_circle_line(circle, Line(Point(0, 1), Point(1, 1)))  # => True
```

## `intersect_circle_segment`

[ソース](../floating.py#L1294)

円と線分が交わるかどうかを判定します。

```python
intersect_circle_segment(circle: Circle, segment: Segment) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle` | `Circle` | 判定対象の円。 |
| `segment` | `Segment` | 判定対象の線分。 |

**戻り値**

EPS の許容誤差で円周と線分に共通点がある場合に True を返します。円盤の内部に完全に収まる線分は False を返します。長さ 0 の線分や半径 0 の円も扱えます。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, Segment, intersect_circle_segment

circle = Circle(Point(0, 0), 1)
intersect_circle_segment(circle, Segment(Point(2, 0), Point(3, 0)))  # => False
```

## `circle_line_cross_points`

[ソース](../floating.py#L1325) · [AOJ · CGL_7_D](../../../test/aoj/CGL_7_D.test.py)

円と無限直線の交点を返します。

```python
circle_line_cross_points(circle: Circle, line: LineLike) -> tuple[Point, Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle` | `Circle` | 交差する円。 |
| `line` | `LineLike` | 交点を求める直線。 |

**戻り値**

辞書順に並べた 2 つの交点。接する場合は同じ点を 2 回返します。EPS 以下の隙間は接しているものとして扱います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線を定める 2 点が一致する場合、または直線と円の隙間が EPS を超える場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Line, Point, circle_line_cross_points

circle = Circle(Point(0, 0), 1)
axis = Line(Point(0, 0), Point(1, 0))
sorted(p.x for p in circle_line_cross_points(circle, axis))  # => [-1.0, 1.0]
```

## `circle_circle_cross_points`

[ソース](../floating.py#L1370) · [AOJ · CGL_7_E](../../../test/aoj/CGL_7_E.test.py)

2 つの円の交点を返します。

```python
circle_circle_cross_points(circle1: Circle, circle2: Circle) -> tuple[Point, Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle1` | `Circle` | 1 つ目の円。 |
| `circle2` | `Circle` | 2 つ目の円。 |

**戻り値**

辞書順に並べた 2 つの交点。接する場合は同じ点を 2 回返します。半径がともに 0 で中心が一致する場合は、その中心を 2 回返します。隙間が EPS 以下なら接しているものとして扱います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | EPS の許容誤差でも円周が交わらない場合、または半径が正の円が一致して交点が無数にある場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, circle_circle_cross_points

a, b = Circle(Point(0, 0), 5), Circle(Point(6, 0), 5)
sorted(round(p.y, 6) for p in circle_circle_cross_points(a, b))  # => [-4.0, 4.0]
```

## `tangent_points_from_point`

[ソース](../floating.py#L1426) · [AOJ · CGL_7_F](../../../test/aoj/CGL_7_F.test.py)

円の外部の点から引いた接線の接点を返します。

```python
tangent_points_from_point(circle: Circle, point: Point) -> list[Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle` | `Circle` | 接する円。 |
| `point` | `Point` | クエリの対象となる点。 |

**戻り値**

外部点の場合は辞書順に並べた 2 つの接点、EPS の許容誤差で境界上の点の場合は 1 点、内部点の場合は [] を返します。半径 0 の円では中心を 1 回返します。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, tangent_points_from_point

circle = Circle(Point(0, 0), 1)
len(tangent_points_from_point(circle, Point(2, 0)))  # => 2
```

## `common_tangent_points`

[ソース](../floating.py#L1469) · [AOJ · CGL_7_G](../../../test/aoj/CGL_7_G.test.py)

各共通接線と 1 つ目の円との接点を返します。

```python
common_tangent_points(circle1: Circle, circle2: Circle) -> list[Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle1` | `Circle` | 1 つ目の円。 |
| `circle2` | `Circle` | 2 つ目の円。 |

**戻り値**

共通接線と ``circle1`` の接点を辞書順に並べ、EPS の許容誤差で重複を除いたもの。正の半径を持つ同心円では [] を返します（一致する円には列挙できる孤立した接点がありません）。半径 0 の円も扱えます。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, common_tangent_points

circle = Circle(Point(0, 0), 1)
len(common_tangent_points(circle, Circle(Point(3, 0), 1)))  # => 4
```

## `polygon_signed_area`

[ソース](../floating.py#L1527)

多角形の符号付き面積を返します。

```python
polygon_signed_area(points: list[Point]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 多角形の頂点を循環順に並べたもの。 |

**戻り値**

符号付き面積。頂点が反時計回りの場合は正です。頂点が 3 個未満の場合は 0 です。桁落ちを抑えるため、乗算前に最初の頂点が原点になるよう座標を平行移動します。末尾に最初の頂点を重ねても構いません。

**時間計算量** — O(n)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, polygon_signed_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_signed_area(triangle[::-1])  # => -6.0
```

## `polygon_area`

[ソース](../floating.py#L1560) · [AOJ · CGL_3_A](../../../test/aoj/CGL_3_A.test.py) · [AOJ · CGL_4_C](../../../test/aoj/CGL_4_C.test.py)

多角形の面積を計算します。

```python
polygon_area(points: list[Point]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 多角形の頂点を循環順に並べたもの。 |

**戻り値** — 非負の多角形面積。

**時間計算量** — O(n)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_area(triangle)  # => 6.0
```

## `is_convex_polygon`

[ソース](../floating.py#L1584) · [AOJ · CGL_3_B](../../../test/aoj/CGL_3_B.test.py)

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
from cplib.geometry.floating import Point, is_convex_polygon

is_convex_polygon([Point(0, 0), Point(2, 0), Point(0, 2)])  # => True
```

## `contains_point_in_polygon`

[ソース](../floating.py#L1602) · [AOJ · CGL_3_C](../../../test/aoj/CGL_3_C.test.py)

多角形に対する点の位置を分類します。

```python
contains_point_in_polygon(points: list[Point], point: Point) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 単純多角形の頂点を周回順に並べたもの。連続する頂点が一致しても、末尾に最初の頂点を重ねても構いません。 |
| `point` | `Point` | クエリの対象となる点。 |

**戻り値**

内部なら ``POINT_INSIDE_POLYGON``、境界上なら ``POINT_ON_POLYGON``、それ以外は ``POINT_OUTSIDE_POLYGON``。空の入力は外部と判定し、頂点が 1 個なら点、2 個なら線分として扱います。

**時間計算量** — O(n)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import POINT_INSIDE_POLYGON, Point, contains_point_in_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_polygon(triangle, Point(1, 1)) == POINT_INSIDE_POLYGON  # => True
```

## `contains_point_in_convex_polygon`

[ソース](../floating.py#L1637)

点を外部（0）、境界上（1）、内部（2）に分類します。

厳密に凸な多角形の頂点を時計回りまたは反時計回りに指定し、末尾に始点を重ねないでください。頂点数が 0、1、2 の凸包も扱えます。

```python
contains_point_in_convex_polygon(points: list[Point], point: Point) -> int
```

**時間計算量** — O(log n)

**使用例**

```python
from cplib.geometry.floating import POINT_ON_POLYGON, Point, contains_point_in_convex_polygon

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
contains_point_in_convex_polygon(triangle, Point(2, 0)) == POINT_ON_POLYGON  # => True
```

## `convex_hull`

[ソース](../floating.py#L1654)

辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。

座標が厳密に一致する点は最初の点を残して重複を除きます。入力が共線の場合、両端点を返します。keep_collinear を指定した場合は、異なるすべての点をソート順に返します。

```python
convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, convex_hull

points = [Point(0, 0), Point(1, 1), Point(4, 0), Point(0, 4)]
convex_hull(points)  # => [0, 2, 3]
```

## `convex_polygon_diameter`

[ソース](../floating.py#L1676) · [AOJ · CGL_4_B](../../../test/aoj/CGL_4_B.test.py)

凸多角形において最も遠い位置にある 2 点のペアを返します。

```python
convex_polygon_diameter(points: list[Point]) -> tuple[int, int, float]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 凸多角形の頂点を時計回りまたは反時計回りに指定します。連続する重複点と、末尾に繰り返した先頭の頂点は無視します。すべての頂点が共線でも構いません。 |

**戻り値**

``(i, j, squared_distance)`` という形式で、最も遠い頂点ペアを示します。元のリストの添字を使用しています。すべての値が等しい場合は (0, 0, 0.0) が返されます。キャリパー回転には EPS ではなく厳密な浮動小数点比較を採用しています。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 入力が空の場合。 |

**時間計算量** — O(n)

**空間計算量** — 頂点と添字のリストに O(n) の領域。

**使用例**

```python
from cplib.geometry.floating import Point, convex_polygon_diameter

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
i, j, distance2 = convex_polygon_diameter(triangle)
sorted((i, j)), distance2  # => ([1, 2], 25.0)
```

## `convex_cut`

[ソース](../floating.py#L1732) · [AOJ · CGL_4_C](../../../test/aoj/CGL_4_C.test.py)

向きのある直線で凸多角形を切ります。

```python
convex_cut(points: list[Point], line: LineLike) -> list[Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 凸多角形の頂点を循環順に並べたもの。 |
| `line` | `LineLike` | 有向直線。返される多角形はこの直線の左側です。 |

**戻り値**

切り取られた多角形の頂点を入力と同じ周回方向に並べたもの、または []。距離に EPS を適用して境界上と判定された点は残します。残った元の頂点は共有され、交点は新しい Point オブジェクトになります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線を定める 2 点が一致する場合。多角形が空の場合も同様です。 |

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Line, Point, convex_cut, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
line = Line(Point(2, 1), Point(2, 0))  # Keep x >= 2.
polygon_area(convex_cut(triangle, line))  # => 1.5
```

## `closest_pair_distance`

[ソース](../floating.py#L1785) · [AOJ · CGL_5_A](../../../test/aoj/CGL_5_A.test.py)

全点対のユークリッド距離の最小値を返します。

```python
closest_pair_distance(points: list[Point]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 座標が有限の点を少なくとも 2 点指定します。リストの順序は変わりません。 |

**戻り値**

添字が異なる 2 点間の距離の最小値。座標が重複する場合は 0 です。距離の二乗による不要なオーバーフローやアンダーフローを避けるため、hypot を使います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が 2 個未満の場合。 |

**時間計算量** — O(n log n)。ボトムアップの分割統治法を使用。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, closest_pair_distance

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
closest_pair_distance(triangle)  # => 3.0
```

## `minimum_enclosing_circle`

[ソース](../floating.py#L1867) · [AOJ · CGL_5_B](../../../test/aoj/CGL_5_B.test.py)

すべての点を囲む最小の円を返します。

```python
minimum_enclosing_circle(points: list[Point]) -> Circle
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[Point]` | 空でない有限座標点のリスト。重複値の入力も許容されます。入力順序は保持されます。 |

**戻り値**

最小包含円。浮動小数点数の丸め誤差があり、包含判定では相対許容誤差として EPS を使い、絶対誤差の上限も EPS とします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が与えられない場合。 |

**時間計算量** — 無作為に並べ替えた場合の期待計算量は O(n)、最悪計算量は O(n**3) です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, minimum_enclosing_circle

circle = minimum_enclosing_circle([Point(0, 0), Point(4, 0), Point(2, 1)])
circle.center == Point(2, 0) and circle.on_circle(Point(4, 0))  # => True
```

## `circle_circle_intersection_area`

[ソース](../floating.py#L1917) · [AOJ · CGL_7_I](../../../test/aoj/CGL_7_I.test.py)

2 つの円に共通する領域の面積を計算します。

```python
circle_circle_intersection_area(circle1: Circle, circle2: Circle) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle1` | `Circle` | 1 つ目の円。 |
| `circle2` | `Circle` | 2 つ目の円。 |

**戻り値**

非負の円盤交差領域の面積。半径 0 の円盤の面積は 0 とみなされます。重複の有無や包含関係の判定には EPS ではなく厳密な浮動小数点比較を使用するため、小さな円盤が自動的に 0 と判定されることはありません。

**時間計算量** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, circle_circle_intersection_area

circle = Circle(Point(0, 0), 1)
round(circle_circle_intersection_area(circle, Circle(Point(1, 0), 1)), 4)  # => 1.2284
```

## `circle_polygon_intersection_area`

[ソース](../floating.py#L1960) · [AOJ · CGL_7_H](../../../test/aoj/CGL_7_H.test.py)

円と単純な多角形に共通する領域の面積を計算します。

```python
circle_polygon_intersection_area(circle: Circle, polygon: list[Point]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `circle` | `Circle` | 円。 |
| `polygon` | `list[Point]` | 多角形の頂点を循環順に並べたもの。 |

**戻り値**

頂点の向きによらない、非負の円盤と多角形の共通部分の面積。頂点が 3 個未満の場合や半径 0 の円では 0 を返します。小さな面積を保つため、EPS を使わず浮動小数点数を厳密に比較します。

**時間計算量** — O(n)、ここで ``n = len(polygon)``。

**空間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, circle_polygon_intersection_area

circle = Circle(Point(0, 0), 1)
triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
round(circle_polygon_intersection_area(circle, triangle), 4)  # Quarter disk  => 0.7854
```

## `koch_curve_points`

[ソース](../floating.py#L2027) · [AOJ · ALDS1_5_C](../../../test/aoj/ALDS1_5_C.test.py)

コッホ曲線の区間を構成する点を返します。

```python
koch_curve_points(start: Point, end: Point, depth: int) -> list[Point]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `Point` | 始点。 |
| `end` | `Point` | 終点。 |
| `depth` | `int` | 置換の繰り返し回数。 |

**戻り値**

``start`` から ``end`` までの曲線上の点で、両端点を含む。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``depth`` が負の場合。 |

**時間計算量** — O(4^depth)

**空間計算量** — O(4^depth)

**使用例**

```python
from cplib.geometry.floating import Point, koch_curve_points

len(koch_curve_points(Point(0, 0), Point(3, 0), depth=1))  # => 5
```

## `argsort`

[ソース](../floating.py#L2069)

原点の偏角を 0 とし、(-pi, pi] の範囲の偏角で安定ソートします。

```python
argsort(points: list[Point]) -> list[Point]
```

**時間計算量** — O(n log n)

**使用例**

```python
from cplib.geometry.floating import Point, argsort

a, b, c = Point(1, 0), Point(0, 1), Point(0, -1)
argsort([a, b, c]) == [c, a, b]  # => True
```

## `signed_angle`

[ソース](../floating.py#L2083)

零ベクトルでない a から b への符号付き回転角をラジアンで返します。

```python
signed_angle(a: Point, b: Point) -> float
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, signed_angle

round(signed_angle(Point(1, 0), Point(0, -1)), 4)  # => -1.5708
```

## `angle`

[ソース](../floating.py#L2098)

2 つの零ベクトルでないベクトルのなす小さい方の角をラジアンで返します。

```python
angle(a: Point, b: Point) -> float
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, angle

round(angle(Point(1, 0), Point(0, -1)), 4)  # => 1.5708
```

## `segment_intersection`

[ソース](../floating.py#L2111)

端点での接触も含め、交わりが 1 点ならその点、重なるなら両端を含む線分、交わらなければ None を返します。

```python
segment_intersection(first: Segment, second: Segment) -> Point | Segment | None
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Point, Segment, segment_intersection

base = Segment(Point(0, 0), Point(2, 0))
vertical = Segment(Point(1, -1), Point(1, 1))
segment_intersection(base, vertical) == Point(1, 0)  # => True
```

## `distance_ll`

[ソース](../floating.py#L2142)

2 つの非退化無限直線間の距離を計算します。

```python
distance_ll(first: Line, second: Line) -> float
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, distance_ll

axis = Line(Point(0, 0), Point(1, 0))
distance_ll(axis, Line(Point(0, 2), Point(1, 2)))  # => 2.0
```

## `distance_ls`

[ソース](../floating.py#L2158)

無限直線と両端を含む線分の間の距離を計算します。

```python
distance_ls(line: Line, segment: Segment) -> float
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Line, Point, Segment, distance_ls

axis = Line(Point(0, 0), Point(1, 0))
distance_ls(axis, Segment(Point(1, 2), Point(3, 4)))  # => 2.0
```

## `circle_segment_cross_points`

[ソース](../floating.py#L2175)

円周の交点を辞書順に 0 個、1 個または 2 個返します。

```python
circle_segment_cross_points(circle: Circle, segment: Segment) -> list[Point]
```

**時間計算量** — O(1)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, Segment, circle_segment_cross_points

circle = Circle(Point(0, 0), 1)
base = Segment(Point(0, 0), Point(2, 0))
circle_segment_cross_points(circle, base)  # => [Point(1.0, 0.0)]
```

## `polygon_perimeter`

[ソース](../floating.py#L2198)

多角形に沿った閉路の全長を返します。

```python
polygon_perimeter(points: list[Point]) -> float
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, polygon_perimeter

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon_perimeter(triangle)  # => 12.0
```

## `polygon_centroid`

[ソース](../floating.py#L2212)

面積が 0 でない単純多角形の面積重心を返します。

```python
polygon_centroid(points: list[Point]) -> Point
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, polygon_centroid

points = [Point(0, 0), Point(3, 0), Point(0, 6)]
polygon_centroid(points) == Point(1, 2)  # => True
```

## `minkowski_sum`

[ソース](../floating.py#L2238)

凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。

どちらも周に沿って頂点を並べた凸多角形とします。向きは任意で、辺上の点を含められます。点、線分、空集合も扱えます。

```python
minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.floating import Point, minkowski_sum

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
hull = minkowski_sum(triangle, triangle)
len(hull), Point(8, 0) in hull  # => (3, True)
```

## `convex_polygon_intersection`

[ソース](../floating.py#L2259)

境界を含む 2 つの凸多角形の共通部分を線形時間で求めます。

結果は最初の多角形と同じ向きに並びます。空または退化した入力も扱えます。2 進座標を厳密に扱い、結果のみを丸めます。

```python
convex_polygon_intersection(first: list[Point], second: list[Point]) -> list[Point]
```

**時間計算量** — O(n + m) の有理演算

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.floating import Point, convex_polygon_intersection, polygon_area

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
inner = [Point(0, 0), Point(1, 0), Point(0, 2)]
polygon_area(convex_polygon_intersection(triangle, inner))  # => 1.0
```

## `half_plane_intersection`

[ソース](../floating.py#L2285)

各有向直線の左側の閉半平面の共通部分を求め、浮動小数点座標の頂点を反時計回りに返します。

共通部分が空なら []、点または線分なら 1 個または 2 個の頂点、非有界なら None を返します。入力された 2 進数を厳密に扱い、結果のみを丸めます。

```python
half_plane_intersection(lines: list[Line]) -> list[Point] | None
```

**時間計算量** — O(n log n) の有理数演算

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Line, Point, half_plane_intersection

a, b, c = Point(0, 0), Point(4, 0), Point(0, 3)
region = half_plane_intersection([Line(a, b), Line(b, c), Line(c, a)])
len(region)  # => 3
```

## `convex_polygon_distance`

[ソース](../floating.py#L2311)

2 つの閉じた凸多角形間の最小距離を返します。

頂点を周回順に指定してください。点と線分も扱えます。空の入力では ValueError が発生します。多角形が交差または包含関係にある場合は 0 を返します。

```python
convex_polygon_distance(first: list[Point], second: list[Point]) -> float
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.geometry.floating import Point, convex_polygon_distance

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
other = [Point(6, 0), Point(8, 0), Point(6, 2)]
convex_polygon_distance(triangle, other)  # => 2.0
```

## `ConvexPolygon`

[メソッド](#convexpolygon-メソッド) · [ソース](../floating.py#L2343)

接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。

空でない頂点列を時計回りまたは反時計回りに指定し、末尾に始点を重ねないでください。添字は入力に対するものです。構築には O(n)、クエリには O(log n) 時間かかります。

```python
ConvexPolygon(points: list[Point])
```

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import ConvexPolygon, Point

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
polygon = ConvexPolygon(triangle)
polygon.max_dot(Point(1, 1))  # => 4.0
```

### `ConvexPolygon` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`max_dot_index`](#convexpolygonmax_dot_index) | 方向ベクトルとの内積を最大化する添字を 1 つ返す。 | — |
| [`max_dot`](#convexpolygonmax_dot) | 指定方向との内積の最大値を返します。 | — |
| [`line_intersection`](#convexpolygonline_intersection) | 共通部分の端点を、直線の向きに沿って並べて返します。 | O(log n) |
| [`tangents`](#convexpolygontangents) | 外部の点から引いた接線の接点の頂点添字を (left, right) の順に返します。 | O(log n) |

### `ConvexPolygon.max_dot_index`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../floating.py#L2378)

```python
max_dot_index(direction: Point) -> int
```

方向ベクトルとの内積を最大化する添字を 1 つ返す。

### `ConvexPolygon.max_dot`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../floating.py#L2382)

```python
max_dot(direction: Point) -> float
```

指定方向との内積の最大値を返します。

### `ConvexPolygon.line_intersection`

[ConvexPolygon のメソッド](#convexpolygon-メソッド) · [ソース](../floating.py#L2386)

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

## `convex_polygon_width`

[ソース](../floating.py#L2411)

頂点を周回順に並べた空でない凸多角形の最小幅を返します。

点と線分の幅はゼロです。

```python
convex_polygon_width(points: list[Point]) -> float
```

**時間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, convex_polygon_width

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
round(convex_polygon_width(triangle), 6)  # => 2.4
```

## `minimum_bounding_rectangle`

[ソース](../floating.py#L2432)

凸多角形を囲む最小面積の長方形の反時計回りの角を返します。

頂点を時計回りまたは反時計回りに指定してください。空集合、1 点、または共線の入力では、異なる端点を辞書順に返します。

```python
minimum_bounding_rectangle(points: list[Point]) -> list[Point]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Point, minimum_bounding_rectangle

triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
len(minimum_bounding_rectangle(triangle))  # => 4
```

## `circle_union_area`

[ソース](../floating.py#L2463) · [AOJ · CGL_7_I.union](../../../test/aoj/CGL_7_I.union.test.py)

重複する円盤と半径 0 の円盤を無視し、閉円盤の和集合の面積を返します。

他の円に覆われる角度の範囲を走査し、露出した円弧に沿って反時計回りに積分します。桁落ちを抑えるために連結成分ごとに原点を取ります。重なりと包含の判定には EPS を使わず、計算した距離をそのまま比較します。

```python
circle_union_area(circles: list[Circle]) -> float
```

**時間計算量** — O(n^2 log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.geometry.floating import Circle, Point, circle_union_area

circle = Circle(Point(0, 0), 1)
round(circle_union_area([circle, Circle(Point(1, 0), 1)]), 4)  # => 5.0548
```
