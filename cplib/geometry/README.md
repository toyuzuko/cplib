# cplib.geometry

`cplib.geometry` contains integer, rational, and floating-point geometry algorithms.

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

## Modules

### `floating.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `set_eps` | function | `set_eps(eps: float) -> None` | Set the module-wide tolerance for floating-point geometry. | Time: O(1) |
| `get_eps` | function | `get_eps() -> float` | Return the current module-wide floating-point tolerance. | Time: O(1) |
| `sgn` | function | `sgn(x: float, eps: float \| None = None) -> int` | Return the sign of ``x`` under a tolerance. | Time: O(1) |
| `equals` | function | `equals(a: float, b: float, eps: float \| None = None) -> bool` | Return whether two floating-point values are equal under tolerance. | Time: O(1) |
| `Point` | class | `Point(x: float, y: float)` | 2D point or vector with floating-point coordinates. | Space: O(1) |
| `AffineTransform` | class | `AffineTransform(...)` | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). | Space: O(1) |
| `Line` | class | `Line(start: Point, end: Point)` | Directed line represented by two points. | Space: O(1) |
| `Segment` | class | `Segment(...)` | Line segment represented by two endpoints. | Space: O(1) |
| `Circle` | class | `Circle(center: Point, radius: float)` | Circle with floating-point center and radius. | Space: O(1) |
| `dot` | function | `dot(p1: Point, p2: Point) -> float` | Return the dot product of two vectors. | Time: O(1) |
| `cross` | function | `cross(p1: Point, p2: Point) -> float` | Return the cross product of two vectors. | Time: O(1) |
| `norm2` | function | `norm2(p: Point) -> float` | Return the squared Euclidean norm of a vector. | Time: O(1) |
| `abs` | function | `abs(p: Point) -> float` | Return the Euclidean norm of a vector. | Time: O(1) |
| `orient` | function | `orient(a: Point, b: Point, c: Point) -> int` | Return the orientation sign of finite binary coordinates, independent of EPS. | Time: O(1) for fixed-width float inputs |
| `ccw` | function | `ccw(a: Point, b: Point, c: Point) -> int` | Classify the position of ``c`` against directed segment ``a-b``. | Time: O(1) |
| `is_parallel` | function | `is_parallel(line1: LineLike, line2: LineLike) -> bool` | Return whether two lines are parallel. | Time: O(1) |
| `is_orthogonal` | function | `is_orthogonal(line1: LineLike, line2: LineLike) -> bool` | Return whether two lines are orthogonal. | Time: O(1) |
| `projection` | function | `projection(line: LineLike, point: Point) -> Point` | Return the orthogonal projection of a point onto a line. | Time: O(1) |
| `reflection` | function | `reflection(line: LineLike, point: Point) -> Point` | Return the reflection of a point across a line. | Time: O(1) |
| `intersect` | function | `intersect(segment1: Segment, segment2: Segment) -> bool` | Return whether two segments intersect. | Time: O(1) |
| `cross_point` | function | `cross_point(line1: LineLike, line2: LineLike) -> Point` | Return the intersection point of two non-parallel lines. | Time: O(1) |
| `distance_pp` | function | `distance_pp(point1: Point, point2: Point) -> float` | Return the distance between two points. | Time: O(1) |
| `distance_lp` | function | `distance_lp(line: LineLike, point: Point) -> float` | Return the distance from a point to a line. | Time: O(1) |
| `distance_sp` | function | `distance_sp(segment: Segment, point: Point) -> float` | Return the distance from a point to a segment. | Time: O(1) |
| `distance_ss` | function | `distance_ss(segment1: Segment, segment2: Segment) -> float` | Return the distance between two segments. | Time: O(1) |
| `distance` | function | `distance(obj1: Point \| LineLike, obj2: Point \| LineLike) -> float` | Return the Euclidean distance between supported geometry objects. | Time: O(1) |
| `circle_relation` | function | `circle_relation(circle1: Circle, circle2: Circle) -> int` | Classify the positional relationship of two circles. | Time: O(1) |
| `triangle_incircle` | function | `triangle_incircle(a: Point, b: Point, c: Point) -> Circle` | Return the incircle of a triangle. | Time: O(1) |
| `triangle_circumcircle` | function | `triangle_circumcircle(a: Point, b: Point, c: Point) -> Circle` | Return the circumcircle of a triangle. | Time: O(1) |
| `intersect_circle_line` | function | `intersect_circle_line(circle: Circle, line: LineLike) -> bool` | Return whether a circle and an infinite line intersect. | Time: O(1) |
| `intersect_circle_segment` | function | `intersect_circle_segment(circle: Circle, segment: Segment) -> bool` | Return whether a circle and a segment intersect. | Time: O(1) |
| `circle_line_cross_points` | function | `circle_line_cross_points(circle: Circle, line: LineLike) -> tuple[Point, Point]` | Return the intersection points of a circle and an infinite line. | Time: O(1) |
| `circle_circle_cross_points` | function | `circle_circle_cross_points(circle1: Circle, circle2: Circle) -> tuple[Point, Point]` | Return the intersection points of two circles. | Time: O(1) |
| `tangent_points_from_point` | function | `tangent_points_from_point(circle: Circle, point: Point) -> list[Point]` | Return tangent points from an external point to a circle. | Time: O(1) |
| `common_tangent_points` | function | `common_tangent_points(circle1: Circle, circle2: Circle) -> list[Point]` | Return tangent points on the first circle for common tangents. | Time: O(1) |
| `polygon_signed_area` | function | `polygon_signed_area(points: list[Point]) -> float` | Return the signed area of a polygon. | Time: O(n) |
| `polygon_area` | function | `polygon_area(points: list[Point]) -> float` | Return the area of a polygon. | Time: O(n) |
| `is_convex_polygon` | function | `is_convex_polygon(points: list[Point], allow_collinear: bool = True, *, allow_degenerate: bool…` | Test a simple cyclic polygon for convexity in either orientation. | Time: O(n) |
| `contains_point_in_polygon` | function | `contains_point_in_polygon(points: list[Point], point: Point) -> int` | Classify a point against a polygon. | Time: O(n) |
| `contains_point_in_convex_polygon` | function | `contains_point_in_convex_polygon(points: list[Point], point: Point) -> int` | Classify a point as outside (0), boundary (1), or inside (2). | Time: O(log n) |
| `convex_hull` | function | `convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]` | Return CCW hull indices from the lexicographic minimum. | Time: O(n log n) |
| `convex_polygon_diameter` | function | `convex_polygon_diameter(points: list[Point]) -> tuple[int, int, float]` | Return one farthest pair on a convex polygon. | Time: O(n) |
| `convex_cut` | function | `convex_cut(points: list[Point], line: LineLike) -> list[Point]` | Cut a convex polygon by a directed line. | Time: O(n) |
| `closest_pair_distance` | function | `closest_pair_distance(points: list[Point]) -> float` | Return the minimum Euclidean distance among point pairs. | Time: O(n log n), using bottom-up divide and conquer. |
| `minimum_enclosing_circle` | function | `minimum_enclosing_circle(points: list[Point]) -> Circle` | Return the minimum circle enclosing all points. | Time: Expected O(n) over random shuffling; O(n**3) in the worst case. |
| `circle_circle_intersection_area` | function | `circle_circle_intersection_area(circle1: Circle, circle2: Circle) -> float` | Return the area common to two circles. | Time: O(1) |
| `circle_polygon_intersection_area` | function | `circle_polygon_intersection_area(circle: Circle, polygon: list[Point]) -> float` | Return the area common to a circle and a simple polygon. | Time: O(n), where ``n = len(polygon)``. |
| `koch_curve_points` | function | `koch_curve_points(start: Point, end: Point, depth: int) -> list[Point]` | Return points on a Koch curve segment. | Time: O(4^depth) |
| `argsort` | function | `argsort(points: list[Point]) -> list[Point]` | Sort stably by polar angle in (-pi, pi], giving the origin angle zero. | Time: O(n log n) |
| `signed_angle` | function | `signed_angle(a: Point, b: Point) -> float` | Return the signed rotation in radians from a to b, both nonzero. | Time: O(1) |
| `angle` | function | `angle(a: Point, b: Point) -> float` | Return the smaller angle between two nonzero vectors in radians. | Time: O(1) |
| `segment_intersection` | function | `segment_intersection(first: Segment, second: Segment) -> Point \| Segment \| None` | Return a single point, a closed overlap, or None, including endpoint contact. | Time: O(1) |
| `distance_ll` | function | `distance_ll(first: Line, second: Line) -> float` | Return the distance between two nondegenerate infinite lines. | Time: O(1) |
| `distance_ls` | function | `distance_ls(line: Line, segment: Segment) -> float` | Return the distance between an infinite line and a closed segment. | Time: O(1) |
| `circle_segment_cross_points` | function | `circle_segment_cross_points(circle: Circle, segment: Segment) -> list[Point]` | Return zero, one or two circumference intersections in lexical order. | Time: O(1) |
| `polygon_perimeter` | function | `polygon_perimeter(points: list[Point]) -> float` | Return the length of the closed walk along the polygon. | Time: O(n) |
| `polygon_centroid` | function | `polygon_centroid(points: list[Point]) -> Point` | Return the area centroid of a simple polygon of nonzero area. | Time: O(n) |
| `minkowski_sum` | function | `minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]` | Return the convex Minkowski sum in CCW order from its lexicographic minimum. | Time: O(n + m) |
| `convex_polygon_intersection` | function | `convex_polygon_intersection(first: list[Point], second: list[Point]) -> list[Point]` | Intersect two closed convex polygons in linear time. | Time: O(n + m) rational operations |
| `half_plane_intersection` | function | `half_plane_intersection(lines: list[Line]) -> list[Point] \| None` | Intersect closed left half-planes, returning floating vertices in CCW order. | Time: O(n log n) rational operations |
| `convex_polygon_distance` | function | `convex_polygon_distance(first: list[Point], second: list[Point]) -> float` | Return the minimum distance between two closed convex polygons. | Time: O(n + m) |
| `ConvexPolygon` | class | `ConvexPolygon(points: list[Point])` | Index a strict convex polygon for tangent and maximum dot product queries. | Space: O(n) |
| `convex_polygon_width` | function | `convex_polygon_width(points: list[Point]) -> float` | Return the minimum width of a nonempty convex polygon in cyclic order. | Time: O(n) |
| `minimum_bounding_rectangle` | function | `minimum_bounding_rectangle(points: list[Point]) -> list[Point]` | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. | Time: O(n) |
| `circle_union_area` | function | `circle_union_area(circles: list[Circle]) -> float` | Return the union area of closed disks, ignoring duplicates and point disks. | Time: O(n^2 log n) |

### `integer.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `Point` | class | `Point(x: int, y: int)` | 2D point with integer coordinates. | Space: O(1) |
| `argsort` | function | `argsort(points: list[Point]) -> list[Point]` | Sort points by angle around the origin. | Time: O(n log n), where n is the number of points |
| `closest_points` | function | `closest_points(points: list[Point]) -> tuple[int, int]` | Find the pair of points with minimum Euclidean distance. | Time: O(n log n), where n is the number of points |
| `convex_hull` | function | `convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]` | Return CCW hull indices from the lexicographic minimum. | Time: O(n log n) |
| `convex_layers` | function | `convex_layers(points: list[Point]) -> list[int]` | Compute onion-decomposition layers of distinct integer points. | Time: ``O(n log^2 n)`` |
| `furthest_points` | function | `furthest_points(points: list[Point]) -> tuple[int, int]` | Find the pair of points with maximum Euclidean distance. | Time: O(n log n), where n is the number of points |
| `minimum_enclosing_circle` | function | `minimum_enclosing_circle(points: list[Point]) -> Circle` | Return the exact minimum enclosing circle of a nonempty point set. | Time: Expected O(n), worst case O(n**3) |
| `AffineTransform` | class | `AffineTransform(...)` | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). | Space: O(1) |
| `Line` | class | `Line(start: Point, end: Point)` | Directed infinite line through two distinct points. | Space: O(1) |
| `Segment` | class | `Segment(start: Point, end: Point)` | Line segment defined by two endpoints. | Space: O(1) |
| `count_manhattan_intersections` | function | `count_manhattan_intersections(segments: list[Segment]) -> int` | Count intersections between horizontal and vertical line segments. | Time: O(n log n), where n is the number of segments. |
| `Circle` | class | `Circle(center: Point, radius: int)` | Circle represented exactly with scaled integer center coordinates. | Space: O(1) |
| `manhattan_mst` | function | `manhattan_mst(points: list[Point]) -> tuple[list[tuple[int, int]], int]` | Compute a minimum spanning tree under Manhattan distance. | Time: O(n log n), where n is the number of points |
| `euclidean_mst` | function | `euclidean_mst(points: list[Point]) -> list[tuple[int, int]]` | Compute a minimum spanning tree under Euclidean distance. | Time: O(n log n), where n is the number of points; the construction is deterministic. This counts integer arithmetic operations. |
| `delaunay_edges` | function | `delaunay_edges(points: list[Point]) -> list[tuple[int, int]]` | Return edges of a Delaunay triangulation, plus duplicate-point links. | Time: O(n log n), where n is the number of points; the divide-and-conquer construction is deterministic. This counts integer arithmetic operations, whose bit cost depends on coordinate magnitudes. |
| `orient` | function | `orient(a: Point, b: Point, c: Point) -> int` | Return +1 for left, -1 for right, 0 for collinear. | Time: O(1) |
| `ccw` | function | `ccw(a: Point, b: Point, c: Point) -> int` | Classify a turn or a collinear point behind, on, or beyond a-b. | Time: O(1) |
| `is_parallel` | function | `is_parallel(a: Line \| Segment, b: Line \| Segment) -> bool` | Test whether the direction vectors have zero cross product. | Time: O(1) |
| `is_orthogonal` | function | `is_orthogonal(a: Line \| Segment, b: Line \| Segment) -> bool` | Test whether the direction vectors have zero dot product. | Time: O(1) |
| `is_convex_polygon` | function | `is_convex_polygon(points: list[Point], allow_collinear: bool = True, *, allow_degenerate: bool…` | Test a simple cyclic polygon for convexity in either orientation. | Time: O(n) |
| `contains_point_in_polygon` | function | `contains_point_in_polygon(points: list[Point], point: Point) -> int` | Classify a point as outside (0), boundary (1), or inside (2). | Time: O(n) |
| `contains_point_in_convex_polygon` | function | `contains_point_in_convex_polygon(points: list[Point], point: Point) -> int` | Classify a point as outside (0), boundary (1), or inside (2). | Time: O(log n) |
| `polygon_signed_area2` | function | `polygon_signed_area2(points: list[Point]) -> int` | Return twice the signed area, positive for CCW order. | Time: O(n) |
| `polygon_area2` | function | `polygon_area2(points: list[Point]) -> int` | Return twice the absolute area of a simple polygon. | Time: O(n) |
| `primitive_direction` | function | `primitive_direction(vector: Point) -> Point` | Reduce a nonzero vector by its coordinate gcd, preserving its sign. | Time: O(log C) for coordinate bound C |
| `line_coefficients` | function | `line_coefficients(line: Line \| Segment) -> tuple[int, int, int]` | Return primitive coefficients (a,b,c) for ax+by+c=0 with the first nonzero positive. | Time: O(log C) for coordinate bound C |
| `lattice_points_on_segment` | function | `lattice_points_on_segment(segment: Segment) -> int` | Count lattice points including both endpoints, counting a singleton once. | Time: O(log C) for coordinate bound C |
| `polygon_boundary_lattice_points` | function | `polygon_boundary_lattice_points(points: list[Point]) -> int` | Count lattice points on the boundary of a simple lattice polygon. | Time: O(n log C) for coordinate bound C |
| `polygon_interior_lattice_points` | function | `polygon_interior_lattice_points(points: list[Point]) -> int` | Use Pick's theorem for a simple lattice polygon of positive area without holes. | Time: O(n log C) for coordinate bound C |
| `circle_relation` | function | `circle_relation(a: Circle, b: Circle) -> int` | Classify containment (0), internal touch (1), crossing (2), external touch (3), separation (4). | Time: O(1) |
| `manhattan_distance` | function | `manhattan_distance(a: Point, b: Point) -> int` | Return the L1 distance. | Time: O(1) |
| `chebyshev_distance` | function | `chebyshev_distance(a: Point, b: Point) -> int` | Return the L-infinity distance. | Time: O(1) |
| `manhattan_furthest_points` | function | `manhattan_furthest_points(points: list[Point]) -> tuple[int, int]` | Return distinct indices maximizing Manhattan distance. | Time: O(n) |
| `convex_polygon_diameter` | function | `convex_polygon_diameter(points: list[Point]) -> tuple[int, int, int]` | Return two original indices and their squared distance on a nonempty convex polygon. | Time: O(n) |
| `minkowski_sum` | function | `minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]` | Return the convex Minkowski sum in CCW order from its lexicographic minimum. | Time: O(n + m) |
| `half_plane_intersection` | function | `half_plane_intersection(lines: list[Line]) -> list[RationalPoint] \| None` | Intersect closed left half-planes, returning rational vertices in CCW order. | Time: O(n log n) rational operations |
| `squared_convex_polygon_distance` | function | `squared_convex_polygon_distance(first: list[Point], second: list[Point]) -> Rational` | Return the exact squared minimum distance between two closed convex polygons. | Time: O(n + m) |
| `ConvexPolygon` | class | `ConvexPolygon(points: list[Point])` | Index a strict convex polygon for tangent and maximum dot product queries. | Space: O(n) |
| `squared_convex_polygon_width` | function | `squared_convex_polygon_width(points: list[Point]) -> Rational` | Return the minimum squared width of a nonempty convex polygon in cyclic order. | Time: O(n) |
| `minimum_bounding_rectangle` | function | `minimum_bounding_rectangle(points: list[Point]) -> list[RationalPoint]` | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. | Time: O(n) |
| `delaunay_triangles` | function | `delaunay_triangles(points: list[Point]) -> list[tuple[int, int, int]]` | Enumerate CCW faces of the triangulation used by delaunay_edges. | Time: O(n log n) |
| `VoronoiEdge` | class | `VoronoiEdge(...)` | Dual of a site pair, parameterized by origin + t * direction. | Space: O(1) |
| `VoronoiDiagram` | class | `VoronoiDiagram(...)` | Finite vertices, bisector edges and incident edge indices per input site. | Space: O(n) |
| `voronoi_diagram` | function | `voronoi_diagram(points: list[Point]) -> VoronoiDiagram` | Construct the nearest-site Voronoi diagram with exact rational vertices. | Time: O(n log n) |
| `DynamicConvexHull` | class | `DynamicConvexHull(points: list[Point] \| None = None)` | Maintain a multiset of integer points under arbitrary insertions and deletions. | Space: O(n) |

### `rational.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `Point` | class | `Point(x: Rational \| int, y: Rational \| int)` | 2D point with rational coordinates. | Space: O(1) |
| `argsort` | function | `argsort(points: list[Point]) -> list[Point]` | Sort points by angle around the origin. | Time: O(n log n), where n is the number of points |
| `convex_hull` | function | `convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]` | Return CCW hull indices from the lexicographic minimum. | Time: O(n log n) |
| `Circle` | class | `Circle(center: Point, radius: Rational \| int)` | Circle with rational center coordinates and radius. | Space: O(1) |
| `circumcircle` | function | `circumcircle(points: list[Point]) -> Circle` | Compute the circumcircle of 1-3 points. | Time: O(1) |
| `minimum_enclosing_circle` | function | `minimum_enclosing_circle(points: list[Point]) -> Circle` | Return the exact minimum enclosing circle of a nonempty point set. | Time: Expected O(n), worst case O(n**3) |
| `AffineTransform` | class | `AffineTransform(...)` | Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty). | Space: O(1) |
| `Line` | class | `Line(start: Point, end: Point)` | Directed infinite line through two distinct points. | Space: O(1) |
| `Segment` | class | `Segment(start: Point, end: Point)` | Closed segment, including a single point for coincident endpoints. | Space: O(1) |
| `orient` | function | `orient(a: Point, b: Point, c: Point) -> int` | Return +1 for left, -1 for right, 0 for collinear. | Time: O(1) |
| `ccw` | function | `ccw(a: Point, b: Point, c: Point) -> int` | Classify a turn or a collinear point behind, on, or beyond a-b. | Time: O(1) |
| `is_parallel` | function | `is_parallel(a: Line \| Segment, b: Line \| Segment) -> bool` | Test whether the direction vectors have zero cross product. | Time: O(1) |
| `is_orthogonal` | function | `is_orthogonal(a: Line \| Segment, b: Line \| Segment) -> bool` | Test whether the direction vectors have zero dot product. | Time: O(1) |
| `is_convex_polygon` | function | `is_convex_polygon(points: list[Point], allow_collinear: bool = True, *, allow_degenerate: bool…` | Test a simple cyclic polygon for convexity in either orientation. | Time: O(n) |
| `contains_point_in_polygon` | function | `contains_point_in_polygon(points: list[Point], point: Point) -> int` | Classify a point as outside (0), boundary (1), or inside (2). | Time: O(n) |
| `contains_point_in_convex_polygon` | function | `contains_point_in_convex_polygon(points: list[Point], point: Point) -> int` | Classify a point as outside (0), boundary (1), or inside (2). | Time: O(log n) |
| `cross_point` | function | `cross_point(first: Line \| Segment, second: Line \| Segment) -> Point` | Return the unique intersection of two supporting lines. | Time: O(1) |
| `segment_intersection` | function | `segment_intersection(first: Segment, second: Segment) -> Point \| Segment \| None` | Return a single point, a closed overlap in lexical order, or None. | Time: O(1) |
| `projection` | function | `projection(line: Line \| Segment, point: Point) -> Point` | Project onto a nondegenerate supporting line. | Time: O(1) |
| `reflection` | function | `reflection(line: Line \| Segment, point: Point) -> Point` | Reflect a point across a supporting line. | Time: O(1) |
| `squared_distance_lp` | function | `squared_distance_lp(line: Line \| Segment, point: Point) -> Rational` | Return the squared distance from a point to a supporting line. | Time: O(1) |
| `squared_distance_sp` | function | `squared_distance_sp(segment: Segment, point: Point) -> Rational` | Return the squared distance from a point to a closed segment. | Time: O(1) |
| `squared_distance_ss` | function | `squared_distance_ss(a: Segment, b: Segment) -> Rational` | Return the squared distance between two closed segments. | Time: O(1) |
| `polygon_signed_area` | function | `polygon_signed_area(points: list[Point]) -> Rational` | Return the signed area, positive for CCW order. | Time: O(n) |
| `polygon_area` | function | `polygon_area(points: list[Point]) -> Rational` | Return the area of a simple polygon. | Time: O(n) |
| `polygon_centroid` | function | `polygon_centroid(points: list[Point]) -> Point` | Return the area centroid of a simple polygon of nonzero area. | Time: O(n) |
| `convex_cut` | function | `convex_cut(points: list[Point], line: Line \| Segment) -> list[Point]` | Clip a convex polygon to the closed left half-plane of a directed line. | Time: O(n) |
| `circle_relation` | function | `circle_relation(a: Circle, b: Circle) -> int` | Return 0 for containment, 1/3 for internal/external touch, 2 for crossing, 4 for separation. | Time: O(1) |
| `convex_polygon_diameter` | function | `convex_polygon_diameter(points: list[Point]) -> tuple[int, int, Rational]` | Return two original indices and their squared distance on a nonempty convex polygon. | Time: O(n) |
| `minkowski_sum` | function | `minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]` | Return the convex Minkowski sum in CCW order from its lexicographic minimum. | Time: O(n + m) |
| `convex_polygon_intersection` | function | `convex_polygon_intersection(first: list[Point], second: list[Point]) -> list[Point]` | Intersect two closed convex polygons in linear time. | Time: O(n + m) rational operations |
| `half_plane_intersection` | function | `half_plane_intersection(lines: list[Line]) -> list[Point] \| None` | Intersect closed left half-planes of directed lines. | Time: O(n log n) rational operations |
| `squared_convex_polygon_distance` | function | `squared_convex_polygon_distance(first: list[Point], second: list[Point]) -> Rational` | Return the exact squared minimum distance between two closed convex polygons. | Time: O(n + m) |
| `ConvexPolygon` | class | `ConvexPolygon(points: list[Point])` | Index a strict convex polygon for tangent and maximum dot product queries. | Space: O(n) |
| `squared_convex_polygon_width` | function | `squared_convex_polygon_width(points: list[Point]) -> Rational` | Return the minimum squared width of a nonempty convex polygon in cyclic order. | Time: O(n) |
| `minimum_bounding_rectangle` | function | `minimum_bounding_rectangle(points: list[Point]) -> list[Point]` | Return the CCW corners of a minimum-area rectangle enclosing a convex polygon. | Time: O(n) |
