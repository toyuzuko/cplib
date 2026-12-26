<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.geometry

[English](README.md)

`cplib.geometry` には、整数・有理数・浮動小数点数を扱う幾何アルゴリズムがあります。

座標を整数で扱う場合は [`integer`](docs/integer.ja.md)、有理数なら [`rational`](docs/rational.ja.md)、浮動小数点数なら [`floating`](docs/floating.ja.md) を選びます。シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

使うモジュールを 1 つ選んで明示的にインポートしてください。格子点を扱う場合は `integer`、交点の座標や距離の二乗を厳密に求める場合は `rational`、角度や距離を求めたり近似計算で作図したりする場合は `floating` が適しています。小数で表された座標を厳密に扱うには `Rational.from_string` で読み込みます。`rational` の計算量は有理数演算の回数で表します。

```python
from cplib.geometry import integer as g

points = [g.Point(0, 0), g.Point(3, 0), g.Point(0, 3)]
vertices = [points[i] for i in g.convex_hull(points)]
assert g.contains_point_in_convex_polygon(vertices, g.Point(1, 1)) == g.POINT_INSIDE_POLYGON
circle = g.minimum_enclosing_circle(points)
boundary = [circle.on_circle(p) for p in points]
```

- どのモジュールでも、`convex_hull` は凸包の頂点を元の点列の添字で返します。凸多角形に点が含まれるかを対数時間で判定する場合は、既定の設定で辺の途中にある点を除いてください。境界上の点をすべて残す場合は `keep_collinear=True` を指定します。
- どのモジュールでも、`minimum_enclosing_circle` は与えた点をすべて含む最小の円を返します。少なくとも 1 点が必要です。整数版は中心の座標を共通の分母と整数の分子で表し、有理数版は半径の二乗を保持します。
- `segment.direction()` は線分の始点から終点に向かうベクトルを返します。有理数版では始点と終点が同じ線分も扱えますが、その場合に `slope` を参照すると `ValueError` が発生します。
- 浮動小数点版の `orient` は、浮動小数点数として実際に格納された座標を使って 3 点の向きを判定します。丸め誤差で符号を確定できない場合は、整数演算で正確に判定します。境界の判定には許容誤差 `EPS`（既定値は 1e-10）を使います。点同士の距離が小さい入力では `set_eps` で調整してください。大きな整数を浮動小数点数に変換すると、その時点で精度が失われることがあります。

## アフィン変換

3 つのモジュールには `AffineTransform(a, b, c, d, tx, ty)` があります。既定では恒等変換です。線形部分の行は `(a, b)` と `(c, d)`、平行移動は `(tx, ty)` です。変位ベクトルには `apply_vector` を使ってください。各モジュールで `translation(dx, dy)`、`scaling(sx, sy)`、`rotation90(turns)` を使えます。浮動小数点版では、ラジアンを指定する `rotation(angle)` も使えます。

```python
A = g.AffineTransform
f = A.translation(4, 0) @ A.rotation90()  # rotate, then translate
assert f(g.Point(1, 2)) == g.Point(2, 1)
assert f.apply_vector(g.Point(1, 2)) == g.Point(-2, 1)
assert A.scaling(2).inverse()(g.Point(1, 0)).x.as_integer_ratio() == (1, 2)
```

変換の合成、点への適用、逆変換の計算に必要な算術演算はそれぞれ O(1) 回です。整数版では逆変換の係数を有理数で表します。逆変換が存在しない場合は `ValueError` が発生します。

## 凸多角形と半平面

凸多角形の頂点は時計回りか反時計回りに並べます。点の順序が決まっていない場合は、上の例のように先に凸包を求めてください。

| 操作 | `integer` と `rational` | `floating` | 計算量 |
| --- | --- | --- | --- |
| 最小距離 | `squared_convex_polygon_distance` | `convex_polygon_distance` | O(n + m) |
| 最小幅 | `squared_convex_polygon_width` | `convex_polygon_width` | O(n) |
| 最小面積の外接長方形 | `minimum_bounding_rectangle` | `minimum_bounding_rectangle` | O(n) |
| 有向直線の左側の閉半平面の共通部分 | `half_plane_intersection` | `half_plane_intersection` | O(n log n) |

整数版と有理数版では、距離と幅の二乗を `Rational` で返し、外接長方形や半平面の共通部分の頂点も有理数で表します。多角形が交わる場合や、一方が他方を含む場合、距離は 0 です。浮動小数点版で半平面の共通部分を求めるときは、入力された浮動小数点数を厳密に分数に変換して計算し、出力時に丸めます。

- 各直線は、残したい領域が進行方向の左側に来るように向きを指定します。共通部分が空なら `[]`、非有界なら `None` を返します。長方形の内側に範囲を限定するには、その 4 辺を反時計回りに追加します。共通部分が 1 点なら頂点を 1 個、線分なら両端の 2 個を返します。
- 空でない凸包の頂点を、辺の途中の点を除いて渡すと、`ConvexPolygon(vertices)` を O(n) 時間で構築できます。`max_dot(d)`、`max_dot_index(d)`、`tangents(p)` はそれぞれ O(log n) 時間です。添字は入力の頂点列に対応します。外部の点 p から各接点に向かって見たとき、1 本目の接線では左側に、2 本目では右側に多角形があります。
- 同じオブジェクトで `line_intersection(line)` を呼び出すと、直線との交点を向きに沿って 0 個、1 個または 2 個返します。計算量は O(log n) です。辺と重なる場合は両端点を返します。入力が整数なら交点の座標は有理数です。
- `rational.convex_polygon_intersection` と `floating.convex_polygon_intersection` は、2 つの巡回順の多角形を O(n + m) 回の演算で走査します。共線点を除いた境界は辞書順最小の頂点から始まり、最初の多角形と同じ向きに並びます。空集合、点、線分も扱えます。浮動小数点版は 2 進入力を厳密に処理し、頂点を丸めて返します。

## 整数点集合と浮動小数点の円盤

- [point_pairs_within_distance](docs/integer.ja.md#point_pairs_within_distance) はユークリッド距離が指定値以下の点の添字ペアをすべて列挙します。[ABC234 Ex](../../test/atcoder/abc234ex/point_pairs_within_distance.py) では列挙結果を辞書順にソートして出力します。
- `integer.delaunay_triangles(points)` は頂点の添字を反時計回りに並べた三つ組を返します。`integer.voronoi_diagram(points)` は頂点と辺を厳密に計算し、各母点の領域に接する辺の添字を順不同で返します。各辺は `origin` を基準に `direction` の向きに伸びます。有限の辺には終点 `end` があります。それ以外の辺は半直線か、垂直二等分線全体（`is_line`）です。同じ位置の母点は領域を共有します。
- `floating.circle_union_area(circles)` は、円盤の露出した弧を積分して、O(n² log n) 時間、O(n) 追加領域で面積を求めます。包含される円盤や重複する円盤は 1 つとして数えます。
- `integer.DynamicConvexHull(points)` は `add(p)` と `discard(p)` を O(log² n) 時間で、`max_dot(d)`、`max_dot_point(d)`、`locate(p)` を O(log n) 時間で処理します。削除は同じ点のコピーを 1 つずつ取り除きます。`hull()` は共線点を除いた反時計回りの頂点を返します。初期点集合が分かっている場合は、O(n log n) の一括構築を使ってください。登録した座標は変更しないでください。

```python
dynamic = g.DynamicConvexHull(points)
dynamic.add(g.Point(3, 3))
assert dynamic.max_dot(g.Point(1, 1)) == 6
assert dynamic.locate(g.Point(2, 2)) == g.POINT_INSIDE_POLYGON
dynamic.discard(g.Point(3, 3))
assert dynamic.hull() == vertices
```

## API リファレンス

### [`floating.py`](docs/floating.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`set_eps`](docs/floating.ja.md#set_eps) | function | 浮動小数点版のモジュールで共通の許容誤差を設定します。 |
| [`get_eps`](docs/floating.ja.md#get_eps) | function | モジュールで現在使われている浮動小数点演算の許容誤差を返します。 |
| [`sgn`](docs/floating.ja.md#sgn) | function | 許容誤差を考慮して ``x`` の符号を返します。 |
| [`equals`](docs/floating.ja.md#equals) | function | 許容誤差内で 2 つの浮動小数点数が等しいかどうかを判定します。 |
| [`Point`](docs/floating.ja.md#point) | class | 浮動小数点座標を持つ 2 次元点またはベクトル。 |
| [`AffineTransform`](docs/floating.ja.md#affinetransform) | class | 座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。 |
| [`Line`](docs/floating.ja.md#line) | class | 2 点で表す有向直線。 |
| [`Segment`](docs/floating.ja.md#segment) | class | 2 つの端点で定義される線分。 |
| [`Circle`](docs/floating.ja.md#circle) | class | 浮動小数点値の中心と半径を持つ円。 |
| [`dot`](docs/floating.ja.md#dot) | function | 2 つのベクトルの内積を返します。 |
| [`cross`](docs/floating.ja.md#cross) | function | 2 つのベクトルの外積を返します。 |
| [`norm2`](docs/floating.ja.md#norm2) | function | ベクトルのユークリッドノルムの二乗値を返します。 |
| [`abs`](docs/floating.ja.md#abs) | function | ベクトルのユークリッドノルムを返します。 |
| [`orient`](docs/floating.ja.md#orient) | function | 有限の二進浮動小数点座標に対し、EPS に依存せずに向きを表す符号を返します。 |
| [`ccw`](docs/floating.ja.md#ccw) | function | 有向線分 ``a-b`` に対する点 ``c`` の位置関係を分類します。 |
| [`is_parallel`](docs/floating.ja.md#is_parallel) | function | 2 本の直線が平行かどうかを判定して返します。 |
| [`is_orthogonal`](docs/floating.ja.md#is_orthogonal) | function | 2 本の直線が直交しているかどうかを判定します。 |
| [`projection`](docs/floating.ja.md#projection) | function | 点を直線に正射影した点を返します。 |
| [`reflection`](docs/floating.ja.md#reflection) | function | 直線に関して点を鏡映した位置を返します。 |
| [`intersect`](docs/floating.ja.md#intersect) | function | 2 つの線分が交差するかどうかを判定します。 |
| [`cross_point`](docs/floating.ja.md#cross_point) | function | 平行でない 2 直線の交点を求めます。 |
| [`distance_pp`](docs/floating.ja.md#distance_pp) | function | 2 つの点間の距離を返します。 |
| [`distance_lp`](docs/floating.ja.md#distance_lp) | function | 点と直線の間の距離を計算します。 |
| [`distance_sp`](docs/floating.ja.md#distance_sp) | function | 点から線分までの距離を計算します。 |
| [`distance_ss`](docs/floating.ja.md#distance_ss) | function | 2 つの線分間の距離を返します。 |
| [`distance`](docs/floating.ja.md#distance) | function | サポートされている幾何学オブジェクト間のユークリッド距離を返します。 |
| [`circle_relation`](docs/floating.ja.md#circle_relation) | function | 2 つの円の位置関係を分類します。 |
| [`triangle_incircle`](docs/floating.ja.md#triangle_incircle) | function | 三角形の内接円を返します。 |
| [`triangle_circumcircle`](docs/floating.ja.md#triangle_circumcircle) | function | 三角形の外接円を返します。 |
| [`intersect_circle_line`](docs/floating.ja.md#intersect_circle_line) | function | 円と無限に伸びる直線が交差するかどうかを判定します。 |
| [`intersect_circle_segment`](docs/floating.ja.md#intersect_circle_segment) | function | 円と線分が交わるかどうかを判定します。 |
| [`circle_line_cross_points`](docs/floating.ja.md#circle_line_cross_points) | function | 円と無限直線の交点を返します。 |
| [`circle_circle_cross_points`](docs/floating.ja.md#circle_circle_cross_points) | function | 2 つの円の交点を返します。 |
| [`tangent_points_from_point`](docs/floating.ja.md#tangent_points_from_point) | function | 円の外部の点から引いた接線の接点を返します。 |
| [`common_tangent_points`](docs/floating.ja.md#common_tangent_points) | function | 各共通接線と 1 つ目の円との接点を返します。 |
| [`polygon_signed_area`](docs/floating.ja.md#polygon_signed_area) | function | 多角形の符号付き面積を返します。 |
| [`polygon_area`](docs/floating.ja.md#polygon_area) | function | 多角形の面積を計算します。 |
| [`is_convex_polygon`](docs/floating.ja.md#is_convex_polygon) | function | 任意の向きで単純な閉多角形が凸多角形かどうかをテストします。 |
| [`contains_point_in_polygon`](docs/floating.ja.md#contains_point_in_polygon) | function | 多角形に対する点の位置を分類します。 |
| [`contains_point_in_convex_polygon`](docs/floating.ja.md#contains_point_in_convex_polygon) | function | 点を外部（0）、境界上（1）、内部（2）に分類します。 |
| [`convex_hull`](docs/floating.ja.md#convex_hull) | function | 辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。 |
| [`convex_polygon_diameter`](docs/floating.ja.md#convex_polygon_diameter) | function | 凸多角形において最も遠い位置にある 2 点のペアを返します。 |
| [`convex_cut`](docs/floating.ja.md#convex_cut) | function | 向きのある直線で凸多角形を切ります。 |
| [`closest_pair_distance`](docs/floating.ja.md#closest_pair_distance) | function | 全点対のユークリッド距離の最小値を返します。 |
| [`minimum_enclosing_circle`](docs/floating.ja.md#minimum_enclosing_circle) | function | すべての点を囲む最小の円を返します。 |
| [`circle_circle_intersection_area`](docs/floating.ja.md#circle_circle_intersection_area) | function | 2 つの円に共通する領域の面積を計算します。 |
| [`circle_polygon_intersection_area`](docs/floating.ja.md#circle_polygon_intersection_area) | function | 円と単純な多角形に共通する領域の面積を計算します。 |
| [`koch_curve_points`](docs/floating.ja.md#koch_curve_points) | function | コッホ曲線の区間を構成する点を返します。 |
| [`argsort`](docs/floating.ja.md#argsort) | function | 原点の偏角を 0 とし、(-pi, pi] の範囲の偏角で安定ソートします。 |
| [`signed_angle`](docs/floating.ja.md#signed_angle) | function | 零ベクトルでない a から b への符号付き回転角をラジアンで返します。 |
| [`angle`](docs/floating.ja.md#angle) | function | 2 つの零ベクトルでないベクトルのなす小さい方の角をラジアンで返します。 |
| [`segment_intersection`](docs/floating.ja.md#segment_intersection) | function | 端点での接触も含め、交わりが 1 点ならその点、重なるなら両端を含む線分、交わらなければ None を返します。 |
| [`distance_ll`](docs/floating.ja.md#distance_ll) | function | 2 つの非退化無限直線間の距離を計算します。 |
| [`distance_ls`](docs/floating.ja.md#distance_ls) | function | 無限直線と両端を含む線分の間の距離を計算します。 |
| [`circle_segment_cross_points`](docs/floating.ja.md#circle_segment_cross_points) | function | 円周の交点を辞書順に 0 個、1 個または 2 個返します。 |
| [`polygon_perimeter`](docs/floating.ja.md#polygon_perimeter) | function | 多角形に沿った閉路の全長を返します。 |
| [`polygon_centroid`](docs/floating.ja.md#polygon_centroid) | function | 面積が 0 でない単純多角形の面積重心を返します。 |
| [`minkowski_sum`](docs/floating.ja.md#minkowski_sum) | function | 凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。 |
| [`convex_polygon_intersection`](docs/floating.ja.md#convex_polygon_intersection) | function | 境界を含む 2 つの凸多角形の共通部分を線形時間で求めます。 |
| [`half_plane_intersection`](docs/floating.ja.md#half_plane_intersection) | function | 各有向直線の左側の閉半平面の共通部分を求め、浮動小数点座標の頂点を反時計回りに返します。 |
| [`convex_polygon_distance`](docs/floating.ja.md#convex_polygon_distance) | function | 2 つの閉じた凸多角形間の最小距離を返します。 |
| [`ConvexPolygon`](docs/floating.ja.md#convexpolygon) | class | 接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。 |
| [`convex_polygon_width`](docs/floating.ja.md#convex_polygon_width) | function | 頂点を周回順に並べた空でない凸多角形の最小幅を返します。 |
| [`minimum_bounding_rectangle`](docs/floating.ja.md#minimum_bounding_rectangle) | function | 凸多角形を囲む最小面積の長方形の反時計回りの角を返します。 |
| [`circle_union_area`](docs/floating.ja.md#circle_union_area) | function | 重複する円盤と半径 0 の円盤を無視し、閉円盤の和集合の面積を返します。 |

### [`integer.py`](docs/integer.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Point`](docs/integer.ja.md#point) | class | 整数座標を持つ 2 次元点。 |
| [`argsort`](docs/integer.ja.md#argsort) | function | 原点を中心とした角度で点をソートします。 |
| [`point_pairs_within_distance`](docs/integer.ja.md#point_pairs_within_distance) | function | ユークリッド距離が radius 以下の点の添字ペアを列挙します。 |
| [`closest_points`](docs/integer.ja.md#closest_points) | function | 最小のユークリッド距離を持つ点のペアを求めます。 |
| [`convex_hull`](docs/integer.ja.md#convex_hull) | function | 辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。 |
| [`convex_layers`](docs/integer.ja.md#convex_layers) | function | 異なる整数点からなるオニオン分解層を計算します。 |
| [`furthest_points`](docs/integer.ja.md#furthest_points) | function | ユークリッド距離が最大となる点のペアを求めます。 |
| [`minimum_enclosing_circle`](docs/integer.ja.md#minimum_enclosing_circle) | function | 空でない点集合を覆う最小の円を厳密に求めて返します。 |
| [`AffineTransform`](docs/integer.ja.md#affinetransform) | class | 座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。 |
| [`Line`](docs/integer.ja.md#line) | class | 異なる 2 点を通る有向直線。 |
| [`Segment`](docs/integer.ja.md#segment) | class | 2 つの端点によって定義される線分。 |
| [`count_manhattan_intersections`](docs/integer.ja.md#count_manhattan_intersections) | function | 水平線分と垂直線分の交点をカウントします。 |
| [`Circle`](docs/integer.ja.md#circle) | class | 中心座標を共通の分母と整数の分子で表して厳密に扱う円。 |
| [`manhattan_mst`](docs/integer.ja.md#manhattan_mst) | function | マンハッタン距離を基準とした最小全域木を計算します。 |
| [`euclidean_mst`](docs/integer.ja.md#euclidean_mst) | function | ユークリッド距離を基準とした最小全域木を計算します。 |
| [`delaunay_edges`](docs/integer.ja.md#delaunay_edges) | function | ドロネー三角形分割の辺と、重複する点同士を結ぶ辺を返します。 |
| [`orient`](docs/integer.ja.md#orient) | function | 左方向の場合は+1、右方向の場合は-1、直線上の場合は 0 を返します。 |
| [`ccw`](docs/integer.ja.md#ccw) | function | a から b に向かって左折か右折かを判定します。同一直線上の場合は a の手前、線分上、b の先のいずれかに分類します。 |
| [`is_parallel`](docs/integer.ja.md#is_parallel) | function | 方向ベクトルの外積がゼロかどうかをテストします。 |
| [`is_orthogonal`](docs/integer.ja.md#is_orthogonal) | function | 方向ベクトルの内積がゼロかどうかを判定します。 |
| [`is_convex_polygon`](docs/integer.ja.md#is_convex_polygon) | function | 任意の向きで単純な閉多角形が凸多角形かどうかをテストします。 |
| [`contains_point_in_polygon`](docs/integer.ja.md#contains_point_in_polygon) | function | 点を外部（0）、境界上（1）、内部（2）に分類します。 |
| [`contains_point_in_convex_polygon`](docs/integer.ja.md#contains_point_in_convex_polygon) | function | 点を外部（0）、境界上（1）、内部（2）に分類します。 |
| [`polygon_signed_area2`](docs/integer.ja.md#polygon_signed_area2) | function | 符号付き面積の 2 倍を返します。反時計回りの場合が正です。 |
| [`polygon_area2`](docs/integer.ja.md#polygon_area2) | function | 単純多角形の面積の絶対値の 2 倍を返します。 |
| [`primitive_direction`](docs/integer.ja.md#primitive_direction) | function | 零ベクトルでないベクトルの各座標を、符号を保ったまま座標の最大公約数で割ります。 |
| [`line_coefficients`](docs/integer.ja.md#line_coefficients) | function | ax+by+c=0 の係数を、最大公約数が 1 で、最初の 0 でない係数が正になるように正規化し、(a,b,c) として返します。 |
| [`lattice_points_on_segment`](docs/integer.ja.md#lattice_points_on_segment) | function | 両端点を含む格子点の数を数え、単一点は 1 回としてカウントします。 |
| [`polygon_boundary_lattice_points`](docs/integer.ja.md#polygon_boundary_lattice_points) | function | 単純な格子多角形の境界上にある格子点の数をカウントします。 |
| [`polygon_interior_lattice_points`](docs/integer.ja.md#polygon_interior_lattice_points) | function | 穴がなく面積が正の単純格子多角形にピックの定理を適用します。 |
| [`circle_relation`](docs/integer.ja.md#circle_relation) | function | 2 円の位置関係を包含 (0)、内接 (1)、交差 (2)、外接 (3)、分離 (4) に分類します。 |
| [`manhattan_distance`](docs/integer.ja.md#manhattan_distance) | function | L1 距離を返します。 |
| [`chebyshev_distance`](docs/integer.ja.md#chebyshev_distance) | function | L∞距離を返します。 |
| [`manhattan_furthest_points`](docs/integer.ja.md#manhattan_furthest_points) | function | マンハッタン距離を最大にする相異なる添字の組を返します。 |
| [`convex_polygon_diameter`](docs/integer.ja.md#convex_polygon_diameter) | function | 空でない凸多角形について、2 つの元の添字とその二乗距離を返します。 |
| [`minkowski_sum`](docs/integer.ja.md#minkowski_sum) | function | 凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。 |
| [`half_plane_intersection`](docs/integer.ja.md#half_plane_intersection) | function | 各有向直線の左側の閉半平面の共通部分を求め、有理数座標の頂点を反時計回りに返します。 |
| [`squared_convex_polygon_distance`](docs/integer.ja.md#squared_convex_polygon_distance) | function | 2 つの閉じた凸多角形間の正確な二乗最小距離を返します。 |
| [`ConvexPolygon`](docs/integer.ja.md#convexpolygon) | class | 接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。 |
| [`squared_convex_polygon_width`](docs/integer.ja.md#squared_convex_polygon_width) | function | 循環順序で非空の凸多角形の最小二乗幅を返します。 |
| [`minimum_bounding_rectangle`](docs/integer.ja.md#minimum_bounding_rectangle) | function | 凸多角形を囲む最小面積の長方形の反時計回りの角を返します。 |
| [`delaunay_triangles`](docs/integer.ja.md#delaunay_triangles) | function | delaunay_edges で使用される三角形分割の反時計回り面を列挙します。 |
| [`VoronoiEdge`](docs/integer.ja.md#voronoiedge) | class | 2 つの母点を結ぶドロネー辺に対応するボロノイ辺。`origin + t * direction` で表します。 |
| [`VoronoiDiagram`](docs/integer.ja.md#voronoidiagram) | class | 有限のボロノイ頂点、垂直二等分線上のボロノイ辺、各母点の領域を囲む辺の添字を保持します。 |
| [`voronoi_diagram`](docs/integer.ja.md#voronoi_diagram) | function | 頂点を有理数で厳密に表す最近点ボロノイ図を構築します。 |
| [`DynamicConvexHull`](docs/integer.ja.md#dynamicconvexhull) | class | 挿入と削除を任意の順で行える整数座標の点の多重集合です。 |

### [`rational.py`](docs/rational.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Point`](docs/rational.ja.md#point) | class | 有理数座標を持つ 2 次元点。 |
| [`argsort`](docs/rational.ja.md#argsort) | function | 原点を中心とした角度で点をソートします。 |
| [`convex_hull`](docs/rational.ja.md#convex_hull) | function | 辞書順最小の点から反時計回りに、凸包の頂点の添字を返します。 |
| [`Circle`](docs/rational.ja.md#circle) | class | 中心座標と半径を有理数で指定する円。 |
| [`circumcircle`](docs/rational.ja.md#circumcircle) | function | 1～3 点の外接円を計算します。 |
| [`minimum_enclosing_circle`](docs/rational.ja.md#minimum_enclosing_circle) | function | 空でない点集合を覆う最小の円を厳密に求めて返します。 |
| [`AffineTransform`](docs/rational.ja.md#affinetransform) | class | 座標 (x, y) を (a*x + b*y + tx, c*x + d*y + ty) に写すアフィン変換です。 |
| [`Line`](docs/rational.ja.md#line) | class | 異なる 2 点を通る有向直線。 |
| [`Segment`](docs/rational.ja.md#segment) | class | 両端を含む線分。両端点が一致する場合、単一の点として扱う。 |
| [`orient`](docs/rational.ja.md#orient) | function | 左方向の場合は+1、右方向の場合は-1、直線上の場合は 0 を返します。 |
| [`ccw`](docs/rational.ja.md#ccw) | function | a から b に向かって左折か右折かを判定します。同一直線上の場合は a の手前、線分上、b の先のいずれかに分類します。 |
| [`is_parallel`](docs/rational.ja.md#is_parallel) | function | 方向ベクトルの外積がゼロかどうかをテストします。 |
| [`is_orthogonal`](docs/rational.ja.md#is_orthogonal) | function | 方向ベクトルの内積がゼロかどうかを判定します。 |
| [`is_convex_polygon`](docs/rational.ja.md#is_convex_polygon) | function | 任意の向きで単純な閉多角形が凸多角形かどうかをテストします。 |
| [`contains_point_in_polygon`](docs/rational.ja.md#contains_point_in_polygon) | function | 点を外部（0）、境界上（1）、内部（2）に分類します。 |
| [`contains_point_in_convex_polygon`](docs/rational.ja.md#contains_point_in_convex_polygon) | function | 点を外部（0）、境界上（1）、内部（2）に分類します。 |
| [`cross_point`](docs/rational.ja.md#cross_point) | function | 2 つの線分を延長した直線の一意な交点を返します。 |
| [`segment_intersection`](docs/rational.ja.md#segment_intersection) | function | 交点が 1 つならその点、線分が重なるなら両端を辞書順に並べた閉線分、交わらなければ None を返します。 |
| [`projection`](docs/rational.ja.md#projection) | function | 線分を延長した直線に射影します。線分の両端点は異なる必要があります。 |
| [`reflection`](docs/rational.ja.md#reflection) | function | 線分を延長した直線を軸として、点を鏡映します。 |
| [`squared_distance_lp`](docs/rational.ja.md#squared_distance_lp) | function | 点から線分を延長した直線までの距離の二乗を返します。 |
| [`squared_distance_sp`](docs/rational.ja.md#squared_distance_sp) | function | 両端を含む線分から点までの二乗距離を返します。 |
| [`squared_distance_ss`](docs/rational.ja.md#squared_distance_ss) | function | 両端を含む 2 本の線分間の距離の二乗を計算します。 |
| [`polygon_signed_area`](docs/rational.ja.md#polygon_signed_area) | function | 反時計回りの場合に正の値を返す、符号付き面積を計算します。 |
| [`polygon_area`](docs/rational.ja.md#polygon_area) | function | 単純な多角形の面積を計算します。 |
| [`polygon_centroid`](docs/rational.ja.md#polygon_centroid) | function | 面積が 0 でない単純多角形の面積重心を返します。 |
| [`convex_cut`](docs/rational.ja.md#convex_cut) | function | 凸多角形を有向直線の左側の閉半平面で切り取ります。 |
| [`circle_relation`](docs/rational.ja.md#circle_relation) | function | 包含なら 0、内接・外接ならそれぞれ 1・3、交差なら 2、離れていれば 4 を返します。 |
| [`convex_polygon_diameter`](docs/rational.ja.md#convex_polygon_diameter) | function | 空でない凸多角形について、2 つの元の添字とその二乗距離を返します。 |
| [`minkowski_sum`](docs/rational.ja.md#minkowski_sum) | function | 凸集合のミンコフスキー和を、辞書順最小の頂点から反時計回りに返します。 |
| [`convex_polygon_intersection`](docs/rational.ja.md#convex_polygon_intersection) | function | 境界を含む 2 つの凸多角形の共通部分を線形時間で求めます。 |
| [`half_plane_intersection`](docs/rational.ja.md#half_plane_intersection) | function | 各有向直線の左側の閉半平面の共通部分を求めます。 |
| [`squared_convex_polygon_distance`](docs/rational.ja.md#squared_convex_polygon_distance) | function | 2 つの閉じた凸多角形間の正確な二乗最小距離を返します。 |
| [`ConvexPolygon`](docs/rational.ja.md#convexpolygon) | class | 接線と最大内積のクエリを処理できるように、辺の途中の点を含まない凸多角形を前処理します。 |
| [`squared_convex_polygon_width`](docs/rational.ja.md#squared_convex_polygon_width) | function | 循環順序で非空の凸多角形の最小二乗幅を返します。 |
| [`minimum_bounding_rectangle`](docs/rational.ja.md#minimum_bounding_rectangle) | function | 凸多角形を囲む最小面積の長方形の反時計回りの角を返します。 |
