# cplib.geometry

[日本語](README.ja.md)

`cplib.geometry` contains integer, rational, and floating-point geometry algorithms.

Choose a coordinate system before importing [integer](docs/integer.md), [rational](docs/rational.md) or [floating](docs/floating.md) geometry.
See the [API reference](#api-reference) for signatures, examples and operation costs.

Import one of the modules explicitly. Use `integer` for lattice geometry, `rational`
for exact intersections and squared distances, and `floating` for angles, lengths
and approximate constructions. Use `Rational.from_string` to parse decimal coordinates
exactly. Rational complexity bounds count arithmetic operations.

```python
from cplib.geometry import integer as g

points = [g.Point(0, 0), g.Point(3, 0), g.Point(0, 3)]
vertices = [points[i] for i in g.convex_hull(points)]
assert g.contains_point_in_convex_polygon(vertices, g.Point(1, 1)) == g.POINT_INSIDE_POLYGON
circle = g.minimum_enclosing_circle(points)
boundary = [circle.on_circle(p) for p in points]
```

- All three `convex_hull` functions return original indices, including the floating version.
  Use the default strict hull for logarithmic point queries. Set `keep_collinear=True` to retain every boundary point.
- All three `minimum_enclosing_circle` functions return a circle and reject empty input.
  Integer circles store scaled coordinates. Rational circles store the squared radius.
- Use `segment.direction()` for the vector from start to end. A rational segment may be
  a single point, in which case accessing `slope` raises `ValueError`.
- Floating `orient` tests the represented binary coordinates, recovering ambiguous signs
  with integer arithmetic. Boundary tests use `EPS` (default 1e-10). Adjust it with
  `set_eps` for small-scale inputs. Converting large integers to float can already lose information.

## Affine transformations

All three modules provide `AffineTransform(a, b, c, d, tx, ty)`. The identity
is the default. The linear rows are `(a, b)` and `(c, d)`. The translation
is `(tx, ty)`. Use `apply_vector` for displacements. The constructors
`translation(dx, dy)`, `scaling(sx, sy)` and `rotation90(turns)` are available
in each module. The floating version also accepts `rotation(angle)` in radians.

```python
A = g.AffineTransform
f = A.translation(4, 0) @ A.rotation90()  # rotate, then translate
assert f(g.Point(1, 2)) == g.Point(2, 1)
assert f.apply_vector(g.Point(1, 2)) == g.Point(-2, 1)
assert A.scaling(2).inverse()(g.Point(1, 0)).x.as_integer_ratio() == (1, 2)
```

Composition, application and inversion take O(1) arithmetic operations.
Integer transforms have rational inverses. Singular maps raise `ValueError`
on inversion.

## Convex polygons and half-planes

Pass vertices in clockwise or counterclockwise order. For an unordered point
set, first extract the hull as in the example above.

| Operation | `integer` and `rational` | `floating` | Time |
| --- | --- | --- | --- |
| Minimum distance | `squared_convex_polygon_distance` | `convex_polygon_distance` | O(n + m) |
| Minimum width | `squared_convex_polygon_width` | `convex_polygon_width` | O(n) |
| Minimum-area rectangle | `minimum_bounding_rectangle` | `minimum_bounding_rectangle` | O(n) |
| Closed left half-planes | `half_plane_intersection` | `half_plane_intersection` | O(n log n) |

The squared quantities are `Rational`. Intersecting or nested polygons have
distance zero. Rectangles and half-plane intersections use rational vertices
for both exact modules. The floating half-plane algorithm converts binary
coordinates to exact fractions and rounds the output.

- Direct each line so the allowed side is on its left. The intersection is
  `[]` if empty and `None` if unbounded. To clip to a box, include its four
  sides in counterclockwise order. A point or segment gives one or two vertices.
- Build `ConvexPolygon(vertices)` on a nonempty strict hull in O(n) time.
  Its `max_dot(d)`, `max_dot_index(d)` and `tangents(p)` queries take O(log n).
  Indices refer to the supplied vertices. For an exterior point p the first
  tangent ray keeps the polygon on its left, the second on its right.
- On the same index, `line_intersection(line)` returns zero, one or two
  points in the direction of the line in O(log n) time. An overlapping edge
  gives both endpoints. Integer input yields rational coordinates.
- `rational.convex_polygon_intersection` and `floating.convex_polygon_intersection`
  sweep two cyclic polygons in O(n + m) arithmetic operations. The strict
  boundary starts at the lexicographic minimum and follows the first polygon's
  orientation. Empty sets, points and segments are supported. The floating
  version uses exact binary inputs and rounds the resulting vertices.

## Integer point sets and floating disks

- [point_pairs_within_distance](docs/integer.md#point_pairs_within_distance)
  yields all index pairs within an inclusive Euclidean distance.
  [ABC234 Ex](../../test/atcoder/abc234ex/point_pairs_within_distance.py)
  sorts them for lexicographic output.
- `integer.delaunay_triangles(points)` returns counterclockwise index triples.
  `integer.voronoi_diagram(points)` returns exact vertices, edges and unordered
  incident edge indices per site. Each edge begins at `origin` and follows
  `direction`. A finite edge has an `end`. The other edges are rays or full
  bisectors (`is_line`). Duplicate sites share a cell.
- `floating.circle_union_area(circles)` integrates exposed arcs in O(n² log n)
  time with O(n) extra space. Contained and duplicate disks contribute once.
- `integer.DynamicConvexHull(points)` supports `add(p)` and `discard(p)` in
  O(log² n), and `max_dot(d)`, `max_dot_point(d)` and `locate(p)` in O(log n).
  Each removal consumes one copy. `hull()` returns strict CCW vertices.
  For a known initial set, use the O(n log n) bulk constructor. Keep stored
  coordinates unchanged.

```python
dynamic = g.DynamicConvexHull(points)
dynamic.add(g.Point(3, 3))
assert dynamic.max_dot(g.Point(1, 1)) == 6
assert dynamic.locate(g.Point(2, 2)) == g.POINT_INSIDE_POLYGON
dynamic.discard(g.Point(3, 3))
assert dynamic.hull() == vertices
```

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package geometry
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`floating.py`](docs/floating.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`set_eps`](docs/floating.md#set_eps) | function | Set the module-wide tolerance for floating-point geometry. |
| [`get_eps`](docs/floating.md#get_eps) | function | Return the current module-wide floating-point tolerance. |
| [`sgn`](docs/floating.md#sgn) | function | Return the sign of ``x`` under a tolerance. |
| [`equals`](docs/floating.md#equals) | function | Return whether two floating-point values are equal under tolerance. |
| [`Point`](docs/floating.md#point) | class | 2D point or vector with floating-point coordinates. |
| [`AffineTransform`](docs/floating.md#affinetransform) | class | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). |
| [`Line`](docs/floating.md#line) | class | Directed line represented by two points. |
| [`Segment`](docs/floating.md#segment) | class | Line segment represented by two endpoints. |
| [`Circle`](docs/floating.md#circle) | class | Circle with floating-point center and radius. |
| [`dot`](docs/floating.md#dot) | function | Return the dot product of two vectors. |
| [`cross`](docs/floating.md#cross) | function | Return the cross product of two vectors. |
| [`norm2`](docs/floating.md#norm2) | function | Return the squared Euclidean norm of a vector. |
| [`abs`](docs/floating.md#abs) | function | Return the Euclidean norm of a vector. |
| [`orient`](docs/floating.md#orient) | function | Return the orientation sign of finite binary coordinates, independent of EPS. |
| [`ccw`](docs/floating.md#ccw) | function | Classify the position of ``c`` against directed segment ``a-b``. |
| [`is_parallel`](docs/floating.md#is_parallel) | function | Return whether two lines are parallel. |
| [`is_orthogonal`](docs/floating.md#is_orthogonal) | function | Return whether two lines are orthogonal. |
| [`projection`](docs/floating.md#projection) | function | Return the orthogonal projection of a point onto a line. |
| [`reflection`](docs/floating.md#reflection) | function | Return the reflection of a point across a line. |
| [`intersect`](docs/floating.md#intersect) | function | Return whether two segments intersect. |
| [`cross_point`](docs/floating.md#cross_point) | function | Return the intersection point of two non-parallel lines. |
| [`distance_pp`](docs/floating.md#distance_pp) | function | Return the distance between two points. |
| [`distance_lp`](docs/floating.md#distance_lp) | function | Return the distance from a point to a line. |
| [`distance_sp`](docs/floating.md#distance_sp) | function | Return the distance from a point to a segment. |
| [`distance_ss`](docs/floating.md#distance_ss) | function | Return the distance between two segments. |
| [`distance`](docs/floating.md#distance) | function | Return the Euclidean distance between supported geometry objects. |
| [`circle_relation`](docs/floating.md#circle_relation) | function | Classify the positional relationship of two circles. |
| [`triangle_incircle`](docs/floating.md#triangle_incircle) | function | Return the incircle of a triangle. |
| [`triangle_circumcircle`](docs/floating.md#triangle_circumcircle) | function | Return the circumcircle of a triangle. |
| [`intersect_circle_line`](docs/floating.md#intersect_circle_line) | function | Return whether a circle and an infinite line intersect. |
| [`intersect_circle_segment`](docs/floating.md#intersect_circle_segment) | function | Return whether a circle and a segment intersect. |
| [`circle_line_cross_points`](docs/floating.md#circle_line_cross_points) | function | Return the intersection points of a circle and an infinite line. |
| [`circle_circle_cross_points`](docs/floating.md#circle_circle_cross_points) | function | Return the intersection points of two circles. |
| [`tangent_points_from_point`](docs/floating.md#tangent_points_from_point) | function | Return tangent points from an external point to a circle. |
| [`common_tangent_points`](docs/floating.md#common_tangent_points) | function | Return tangent points on the first circle for common tangents. |
| [`polygon_signed_area`](docs/floating.md#polygon_signed_area) | function | Return the signed area of a polygon. |
| [`polygon_area`](docs/floating.md#polygon_area) | function | Return the area of a polygon. |
| [`is_convex_polygon`](docs/floating.md#is_convex_polygon) | function | Test a simple cyclic polygon for convexity in either orientation. |
| [`contains_point_in_polygon`](docs/floating.md#contains_point_in_polygon) | function | Classify a point against a polygon. |
| [`contains_point_in_convex_polygon`](docs/floating.md#contains_point_in_convex_polygon) | function | Classify a point as outside (0), boundary (1), or inside (2). |
| [`convex_hull`](docs/floating.md#convex_hull) | function | Return CCW hull indices from the lexicographic minimum. |
| [`convex_polygon_diameter`](docs/floating.md#convex_polygon_diameter) | function | Return one farthest pair on a convex polygon. |
| [`convex_cut`](docs/floating.md#convex_cut) | function | Cut a convex polygon by a directed line. |
| [`closest_pair_distance`](docs/floating.md#closest_pair_distance) | function | Return the minimum Euclidean distance among point pairs. |
| [`minimum_enclosing_circle`](docs/floating.md#minimum_enclosing_circle) | function | Return the minimum circle enclosing all points. |
| [`circle_circle_intersection_area`](docs/floating.md#circle_circle_intersection_area) | function | Return the area common to two circles. |
| [`circle_polygon_intersection_area`](docs/floating.md#circle_polygon_intersection_area) | function | Return the area common to a circle and a simple polygon. |
| [`koch_curve_points`](docs/floating.md#koch_curve_points) | function | Return points on a Koch curve segment. |
| [`argsort`](docs/floating.md#argsort) | function | Sort stably by polar angle in (-pi, pi], giving the origin angle zero. |
| [`signed_angle`](docs/floating.md#signed_angle) | function | Return the signed rotation in radians from a to b, both nonzero. |
| [`angle`](docs/floating.md#angle) | function | Return the smaller angle between two nonzero vectors in radians. |
| [`segment_intersection`](docs/floating.md#segment_intersection) | function | Return a single point, a closed overlap, or None, including endpoint contact. |
| [`distance_ll`](docs/floating.md#distance_ll) | function | Return the distance between two nondegenerate infinite lines. |
| [`distance_ls`](docs/floating.md#distance_ls) | function | Return the distance between an infinite line and a closed segment. |
| [`circle_segment_cross_points`](docs/floating.md#circle_segment_cross_points) | function | Return zero, one or two circumference intersections in lexical order. |
| [`polygon_perimeter`](docs/floating.md#polygon_perimeter) | function | Return the length of the closed walk along the polygon. |
| [`polygon_centroid`](docs/floating.md#polygon_centroid) | function | Return the area centroid of a simple polygon of nonzero area. |
| [`minkowski_sum`](docs/floating.md#minkowski_sum) | function | Return the convex Minkowski sum in CCW order from its lexicographic minimum. |
| [`convex_polygon_intersection`](docs/floating.md#convex_polygon_intersection) | function | Intersect two closed convex polygons in linear time. |
| [`half_plane_intersection`](docs/floating.md#half_plane_intersection) | function | Intersect closed left half-planes, returning floating vertices in CCW order. |
| [`convex_polygon_distance`](docs/floating.md#convex_polygon_distance) | function | Return the minimum distance between two closed convex polygons. |
| [`ConvexPolygon`](docs/floating.md#convexpolygon) | class | Index a strict convex polygon for tangent and maximum dot product queries. |
| [`convex_polygon_width`](docs/floating.md#convex_polygon_width) | function | Return the minimum width of a nonempty convex polygon in cyclic order. |
| [`minimum_bounding_rectangle`](docs/floating.md#minimum_bounding_rectangle) | function | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. |
| [`circle_union_area`](docs/floating.md#circle_union_area) | function | Return the union area of closed disks, ignoring duplicates and point disks. |

### [`integer.py`](docs/integer.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Point`](docs/integer.md#point) | class | 2D point with integer coordinates. |
| [`argsort`](docs/integer.md#argsort) | function | Sort points by angle around the origin. |
| [`point_pairs_within_distance`](docs/integer.md#point_pairs_within_distance) | function | Enumerate index pairs at Euclidean distance at most radius. |
| [`closest_points`](docs/integer.md#closest_points) | function | Find the pair of points with minimum Euclidean distance. |
| [`convex_hull`](docs/integer.md#convex_hull) | function | Return CCW hull indices from the lexicographic minimum. |
| [`convex_layers`](docs/integer.md#convex_layers) | function | Compute onion-decomposition layers of distinct integer points. |
| [`furthest_points`](docs/integer.md#furthest_points) | function | Find the pair of points with maximum Euclidean distance. |
| [`minimum_enclosing_circle`](docs/integer.md#minimum_enclosing_circle) | function | Return the exact minimum enclosing circle of a nonempty point set. |
| [`AffineTransform`](docs/integer.md#affinetransform) | class | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). |
| [`Line`](docs/integer.md#line) | class | Directed infinite line through two distinct points. |
| [`Segment`](docs/integer.md#segment) | class | Line segment defined by two endpoints. |
| [`count_manhattan_intersections`](docs/integer.md#count_manhattan_intersections) | function | Count intersections between horizontal and vertical line segments. |
| [`Circle`](docs/integer.md#circle) | class | Circle represented exactly with scaled integer center coordinates. |
| [`manhattan_mst`](docs/integer.md#manhattan_mst) | function | Compute a minimum spanning tree under Manhattan distance. |
| [`euclidean_mst`](docs/integer.md#euclidean_mst) | function | Compute a minimum spanning tree under Euclidean distance. |
| [`delaunay_edges`](docs/integer.md#delaunay_edges) | function | Return edges of a Delaunay triangulation, plus duplicate-point links. |
| [`orient`](docs/integer.md#orient) | function | Return +1 for left, -1 for right, 0 for collinear. |
| [`ccw`](docs/integer.md#ccw) | function | Classify a turn or a collinear point behind, on, or beyond a-b. |
| [`is_parallel`](docs/integer.md#is_parallel) | function | Test whether the direction vectors have zero cross product. |
| [`is_orthogonal`](docs/integer.md#is_orthogonal) | function | Test whether the direction vectors have zero dot product. |
| [`is_convex_polygon`](docs/integer.md#is_convex_polygon) | function | Test a simple cyclic polygon for convexity in either orientation. |
| [`contains_point_in_polygon`](docs/integer.md#contains_point_in_polygon) | function | Classify a point as outside (0), boundary (1), or inside (2). |
| [`contains_point_in_convex_polygon`](docs/integer.md#contains_point_in_convex_polygon) | function | Classify a point as outside (0), boundary (1), or inside (2). |
| [`polygon_signed_area2`](docs/integer.md#polygon_signed_area2) | function | Return twice the signed area, positive for CCW order. |
| [`polygon_area2`](docs/integer.md#polygon_area2) | function | Return twice the absolute area of a simple polygon. |
| [`primitive_direction`](docs/integer.md#primitive_direction) | function | Reduce a nonzero vector by its coordinate gcd, preserving its sign. |
| [`line_coefficients`](docs/integer.md#line_coefficients) | function | Return primitive coefficients (a,b,c) for ax+by+c=0 with the first nonzero positive. |
| [`lattice_points_on_segment`](docs/integer.md#lattice_points_on_segment) | function | Count lattice points including both endpoints, counting a singleton once. |
| [`polygon_boundary_lattice_points`](docs/integer.md#polygon_boundary_lattice_points) | function | Count lattice points on the boundary of a simple lattice polygon. |
| [`polygon_interior_lattice_points`](docs/integer.md#polygon_interior_lattice_points) | function | Use Pick's theorem for a simple lattice polygon of positive area without holes. |
| [`circle_relation`](docs/integer.md#circle_relation) | function | Classify containment (0), internal touch (1), crossing (2), external touch (3), separation (4). |
| [`manhattan_distance`](docs/integer.md#manhattan_distance) | function | Return the L1 distance. |
| [`chebyshev_distance`](docs/integer.md#chebyshev_distance) | function | Return the L-infinity distance. |
| [`manhattan_furthest_points`](docs/integer.md#manhattan_furthest_points) | function | Return distinct indices maximizing Manhattan distance. |
| [`convex_polygon_diameter`](docs/integer.md#convex_polygon_diameter) | function | Return two original indices and their squared distance on a nonempty convex polygon. |
| [`minkowski_sum`](docs/integer.md#minkowski_sum) | function | Return the convex Minkowski sum in CCW order from its lexicographic minimum. |
| [`half_plane_intersection`](docs/integer.md#half_plane_intersection) | function | Intersect closed left half-planes, returning rational vertices in CCW order. |
| [`squared_convex_polygon_distance`](docs/integer.md#squared_convex_polygon_distance) | function | Return the exact squared minimum distance between two closed convex polygons. |
| [`ConvexPolygon`](docs/integer.md#convexpolygon) | class | Index a strict convex polygon for tangent and maximum dot product queries. |
| [`squared_convex_polygon_width`](docs/integer.md#squared_convex_polygon_width) | function | Return the minimum squared width of a nonempty convex polygon in cyclic order. |
| [`minimum_bounding_rectangle`](docs/integer.md#minimum_bounding_rectangle) | function | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. |
| [`delaunay_triangles`](docs/integer.md#delaunay_triangles) | function | Enumerate CCW faces of the triangulation used by delaunay_edges. |
| [`VoronoiEdge`](docs/integer.md#voronoiedge) | class | Dual of a site pair, parameterized by origin + t * direction. |
| [`VoronoiDiagram`](docs/integer.md#voronoidiagram) | class | Finite vertices, bisector edges and incident edge indices per input site. |
| [`voronoi_diagram`](docs/integer.md#voronoi_diagram) | function | Construct the nearest-site Voronoi diagram with exact rational vertices. |
| [`DynamicConvexHull`](docs/integer.md#dynamicconvexhull) | class | Maintain a multiset of integer points under arbitrary insertions and deletions. |

### [`rational.py`](docs/rational.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Point`](docs/rational.md#point) | class | 2D point with rational coordinates. |
| [`argsort`](docs/rational.md#argsort) | function | Sort points by angle around the origin. |
| [`convex_hull`](docs/rational.md#convex_hull) | function | Return CCW hull indices from the lexicographic minimum. |
| [`Circle`](docs/rational.md#circle) | class | Circle with rational center coordinates and radius. |
| [`circumcircle`](docs/rational.md#circumcircle) | function | Compute the circumcircle of 1-3 points. |
| [`minimum_enclosing_circle`](docs/rational.md#minimum_enclosing_circle) | function | Return the exact minimum enclosing circle of a nonempty point set. |
| [`AffineTransform`](docs/rational.md#affinetransform) | class | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). |
| [`Line`](docs/rational.md#line) | class | Directed infinite line through two distinct points. |
| [`Segment`](docs/rational.md#segment) | class | Closed segment, including a single point for coincident endpoints. |
| [`orient`](docs/rational.md#orient) | function | Return +1 for left, -1 for right, 0 for collinear. |
| [`ccw`](docs/rational.md#ccw) | function | Classify a turn or a collinear point behind, on, or beyond a-b. |
| [`is_parallel`](docs/rational.md#is_parallel) | function | Test whether the direction vectors have zero cross product. |
| [`is_orthogonal`](docs/rational.md#is_orthogonal) | function | Test whether the direction vectors have zero dot product. |
| [`is_convex_polygon`](docs/rational.md#is_convex_polygon) | function | Test a simple cyclic polygon for convexity in either orientation. |
| [`contains_point_in_polygon`](docs/rational.md#contains_point_in_polygon) | function | Classify a point as outside (0), boundary (1), or inside (2). |
| [`contains_point_in_convex_polygon`](docs/rational.md#contains_point_in_convex_polygon) | function | Classify a point as outside (0), boundary (1), or inside (2). |
| [`cross_point`](docs/rational.md#cross_point) | function | Return the unique intersection of two supporting lines. |
| [`segment_intersection`](docs/rational.md#segment_intersection) | function | Return a single point, a closed overlap in lexical order, or None. |
| [`projection`](docs/rational.md#projection) | function | Project onto a nondegenerate supporting line. |
| [`reflection`](docs/rational.md#reflection) | function | Reflect a point across a supporting line. |
| [`squared_distance_lp`](docs/rational.md#squared_distance_lp) | function | Return the squared distance from a point to a supporting line. |
| [`squared_distance_sp`](docs/rational.md#squared_distance_sp) | function | Return the squared distance from a point to a closed segment. |
| [`squared_distance_ss`](docs/rational.md#squared_distance_ss) | function | Return the squared distance between two closed segments. |
| [`polygon_signed_area`](docs/rational.md#polygon_signed_area) | function | Return the signed area, positive for CCW order. |
| [`polygon_area`](docs/rational.md#polygon_area) | function | Return the area of a simple polygon. |
| [`polygon_centroid`](docs/rational.md#polygon_centroid) | function | Return the area centroid of a simple polygon of nonzero area. |
| [`convex_cut`](docs/rational.md#convex_cut) | function | Clip a convex polygon to the closed left half-plane of a directed line. |
| [`circle_relation`](docs/rational.md#circle_relation) | function | Return 0 for containment, 1/3 for internal/external touch, 2 for crossing, 4 for separation. |
| [`convex_polygon_diameter`](docs/rational.md#convex_polygon_diameter) | function | Return two original indices and their squared distance on a nonempty convex polygon. |
| [`minkowski_sum`](docs/rational.md#minkowski_sum) | function | Return the convex Minkowski sum in CCW order from its lexicographic minimum. |
| [`convex_polygon_intersection`](docs/rational.md#convex_polygon_intersection) | function | Intersect two closed convex polygons in linear time. |
| [`half_plane_intersection`](docs/rational.md#half_plane_intersection) | function | Intersect closed left half-planes of directed lines. |
| [`squared_convex_polygon_distance`](docs/rational.md#squared_convex_polygon_distance) | function | Return the exact squared minimum distance between two closed convex polygons. |
| [`ConvexPolygon`](docs/rational.md#convexpolygon) | class | Index a strict convex polygon for tangent and maximum dot product queries. |
| [`squared_convex_polygon_width`](docs/rational.md#squared_convex_polygon_width) | function | Return the minimum squared width of a nonempty convex polygon in cyclic order. |
| [`minimum_bounding_rectangle`](docs/rational.md#minimum_bounding_rectangle) | function | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. |

<!-- END GENERATED API -->
