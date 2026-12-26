#!/usr/bin/env python3

from __future__ import annotations

import random
from heapq import merge

from cplib.mathematics.rational import Rational
from cplib.algorithm.sort import merge_sort
from cplib.geometry._planar import (
    AffineMap,
    ConvexQueries,
    Coordinates,
    box_supports,
    build_hull_indices,
    canonical_polygon,
    caliper_pairs,
    consistent_turns,
    incremental_circle,
    locate_convex,
    merge_convex_edges,
)


COUNTER_CLOCKWISE = 1
CLOCKWISE = -1
ONLINE_BACK = 2
ONLINE_FRONT = -2
ON_SEGMENT = 0

POINT_OUTSIDE_POLYGON = 0
POINT_ON_POLYGON = 1
POINT_INSIDE_POLYGON = 2


class Point:
    """
    2D point with rational coordinates.

    Represents a point in 2D space using rational coordinates. Supports
    vector operations including addition, subtraction, dot product, and
    cross product. Coordinates must be finite. All operations maintain exact
    rational arithmetic. Do not mutate coordinates while a point is used as
    a dictionary key or set element.

    Complexity Notation:
        Bounds count rational arithmetic operations. Their cost depends on
        integer bit lengths and gcd normalization; it is not constant in the
        number of coordinate bits.

    Attributes:
        x (Rational): X-coordinate of the point.
        y (Rational): Y-coordinate of the point.

    Args:
        x: X-coordinate.
        y: Y-coordinate.

    Space Complexity:
        O(1)

    Examples:
        >>> p = Point(Rational(1, 2), 2)
        >>> q = Point(1, 1)
        >>> (p + q).x
        Rational(3, 2)
        >>> (p @ q).sign()
        -1
    """
    __slots__ = ('x', 'y')

    def __init__(self, x: Rational | int, y: Rational | int):
        """
        Initialize a point with given coordinates.

        Args:
            x: X-coordinate (Rational or int).
            y: Y-coordinate (Rational or int).

        Returns:
            None.

        Time Complexity:
            O(1) besides the cost of rational construction.
        """
        self.x = Rational.from_finite(x)
        self.y = Rational.from_finite(y)

    def scale(self, k: Rational | int) -> Point:
        """Return the vector multiplied by k."""
        return Point(self.x * k, self.y * k)

    def norm2(self) -> Rational:
        """Return the squared Euclidean norm."""
        return self * self

    def is_zero(self) -> bool:
        """Test whether both coordinates vanish."""
        return not self.x and not self.y

    def rotate90(self) -> Point:
        """Rotate counterclockwise by a quarter turn."""
        return Point(-self.y, self.x)

    def __repr__(self) -> str:
        return f"Point({self.x!r}, {self.y!r})"

    def __add__(self, other: 'Point') -> 'Point':
        """Return the vector sum.

        Args:
            other: Point to add.

        Returns:
            A new point with componentwise sums.

        Time Complexity:
            O(1) rational operations.
        """
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: 'Point') -> 'Point':
        """Return the vector difference.

        Args:
            other: Point to subtract.

        Returns:
            A new point with componentwise differences.

        Time Complexity:
            O(1) rational operations.
        """
        return Point(self.x - other.x, self.y - other.y)

    def __neg__(self) -> 'Point':
        """Return a new point with both coordinates negated.

        Returns:
            The opposite vector.

        Time Complexity:
            O(1) rational operations.
        """
        return Point(-self.x, -self.y)

    def __eq__(self, other: object) -> bool:
        """Compare coordinates exactly.

        Args:
            other: Object to compare with.

        Returns:
            Whether coordinates are equal, or NotImplemented for other types.

        Time Complexity:
            O(1) rational comparisons.
        """
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __mul__(self, other: 'Point') -> Rational:
        """Compute the dot product.

        Args:
            other: Second vector.

        Returns:
            The exact dot product as a Rational.

        Time Complexity:
            O(1) rational operations.
        """
        return self.x * other.x + self.y * other.y

    def __matmul__(self, other: 'Point') -> Rational:
        """Compute the cross product.

        Args:
            other: Second vector.

        Returns:
            The exact cross product as a Rational.

        Time Complexity:
            O(1) rational operations.
        """
        return self.x * other.y - self.y * other.x

    def __lt__(self, other: 'Point') -> bool:
        if self.x != other.x:
            return self.x < other.x
        return self.y < other.y

    def sgn(self) -> int:
        """
        Get the sign/quadrant of the point for angular sorting.

        Returns:
            ``-1`` for points below the x-axis, ``0`` for the non-negative
            x-axis, and ``1`` otherwise.

        Time Complexity:
            O(1)
        """
        if self.y.sign() < 0: return -1
        if self.y.is_zero() and self.x.sign() >= 0: return 0
        return 1

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    @staticmethod
    def dot(p1: 'Point', p2: 'Point') -> Rational:
        """
        Compute dot product of two points (static method).

        Args:
            p1: Point value.
            p2: Point value.

        Returns:
            The exact dot product as a Rational.

        Time Complexity:
            O(1)
        """
        return p1.x * p2.x + p1.y * p2.y

    @staticmethod
    def cross(p1: 'Point', p2: 'Point') -> Rational:
        """
        Compute cross product of two points (static method).

        Args:
            p1: Point value.
            p2: Point value.

        Returns:
            The exact signed cross product as a Rational.

        Time Complexity:
            O(1)
        """
        return p1.x * p2.y - p1.y * p2.x

    @staticmethod
    def squared_distance(p1: 'Point', p2: 'Point') -> Rational:
        """
        Calculate squared distance between two points.

        Args:
            p1: Point value.
            p2: Point value.

        Returns:
            The exact squared Euclidean distance as a Rational.

        Time Complexity:
            O(1)
        """
        dx = p1.x - p2.x
        dy = p1.y - p2.y
        return dx * dx + dy * dy


def argsort(points: list[Point]) -> list[Point]:
    """
    Sort points by angle around the origin.

    Angles increase counter-clockwise in (-pi, pi]: below the x-axis first,
    then the non-negative x-axis, then above the x-axis and the negative
    x-axis. The origin is assigned angle zero. Equal-angle points retain
    their input order; no distance tie-break is applied.

    Args:
        points: List of points to sort.

    Returns:
        A new list containing the original point objects, sorted by angle.
        The input list is not reordered.

    Time Complexity:
        O(n log n), where n is the number of points

    Space Complexity:
        O(n)

    Examples:
        >>> a, b, c = Point(1, 0), Point(0, 1), Point(0, -1)
        >>> argsort([a, b, c]) == [c, a, b]
        True
    """

    items = [(p.sgn(), p) for p in points]

    def cmp_func(item1: tuple[int, Point], item2: tuple[int, Point]) -> bool:
        s1, p1 = item1
        s2, p2 = item2
        if s1 != s2:
            return s1 < s2
        cross = Point.cross(p1, p2)
        return cross.sign() > 0

    return [p for _, p in merge_sort(items, cmp_func)]


def convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]:
    """Return CCW hull indices from the lexicographic minimum.

    Keep the first index at each coordinate. Collinear input yields the
    extremes, or all distinct points in sorted order with keep_collinear.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> points = [Point(0, 0), Point(1, 1), Point(4, 0), Point(0, 4)]
        >>> convex_hull(points)
        [0, 2, 3]
    """
    return build_hull_indices(points, sorted(range(len(points)), key=points.__getitem__), orient, keep_collinear)


class Circle:
    """
    Circle with rational center coordinates and radius.

    Internally stores radius squared to maintain exact rational arithmetic.

    Attributes:
        center (Point): Center point of the circle.
        radius_squared (Rational): Square of the radius.

    Notes:
        The radius itself is not stored, so containment and algebraic
        comparisons remain exact without introducing square roots.

    Args:
        center: Circle center.
        radius: Circle radius.

    Raises:
        ValueError: If radius is negative.

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 2)
        >>> circle.contains(Point(1, 1))
        True
    """
    __slots__ = ('center', 'radius_squared')

    def __init__(self, center: Point, radius: Rational | int):
        """Initialize a circle with center and radius.

        Args:
            center: Center point of the circle.
            radius: Radius of the circle (non-negative).

        Returns:
            None.

        Raises:
            ValueError: If radius is negative.

        Time Complexity:
            O(1) rational operations.
        """
        if isinstance(radius, int):
            radius = Rational(radius, 1)
        if not radius.is_finite() or radius < 0:
            raise ValueError("Radius must be finite and non-negative")
        self.center = center
        self.radius_squared = radius * radius

    @classmethod
    def from_squared_radius(cls, center: Point, radius_squared: Rational) -> 'Circle':
        """
        Create a circle from center and squared radius.

        Args:
            center: Center point of the circle.
            radius_squared: Square of the radius.

        Returns:
            Circle instance.

        Raises:
            ValueError: If radius_squared is negative.

        Time Complexity:
            O(1)
        """
        if not radius_squared.is_finite() or radius_squared < 0:
            raise ValueError("Squared radius must be finite and non-negative")
        circle = cls.__new__(cls)
        circle.center = center
        circle.radius_squared = radius_squared
        return circle

    def contains(self, point: Point) -> bool:
        """
        Check if a point is inside or on the circle.

        Args:
            point: The point to check.

        Returns:
            True if the point is inside or on the circle boundary.

        Time Complexity:
            O(1)
        """
        dx = point.x - self.center.x
        dy = point.y - self.center.y
        return dx * dx + dy * dy <= self.radius_squared

    def on_circle(self, point: Point) -> bool:
        """
        Check if a point is exactly on the circle boundary.

        Args:
            point: The point to check.

        Returns:
            True if the point is on the circle boundary.

        Time Complexity:
            O(1)
        """
        dx = point.x - self.center.x
        dy = point.y - self.center.y
        return dx * dx + dy * dy == self.radius_squared

    def __eq__(self, other: object) -> bool:
        """Check if two circles are equal."""
        if not isinstance(other, Circle):
            return NotImplemented
        return self.center == other.center and self.radius_squared == other.radius_squared

    def __repr__(self) -> str:
        return f"Circle(center={self.center}, radius_squared={self.radius_squared})"


def circumcircle(points: list[Point]) -> Circle:
    """
    Compute the circumcircle of 1-3 points.

    For three non-collinear points this is their unique circumcircle.
    For one point the radius is zero. For two points, or three collinear
    points, use the farthest pair as a diameter. In the collinear case,
    intermediate points are inside the circle, not on its boundary.

    Args:
        points: List of 1-3 Point objects.

    Returns:
        Circle object representing the circumcircle.

    Raises:
        ValueError: If no points or more than 3 points are provided.

    Notes:
        - For 1 point: Returns a circle centered at that point with radius 0
        - For 2 points: Returns the circle with those points as diameter
        - For 3 points: Returns the unique circle through all three
          (if collinear, uses the two furthest points as a diameter)

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> circumcircle(triangle).radius_squared
        Rational(25, 4)
    """
    n = len(points)

    if n == 0: raise ValueError("At least one point is required to define a circumcircle")
    if n == 1: return Circle.from_squared_radius(points[0], Rational(0, 1))
    if n == 2:
        p1, p2 = points
        cx = (p1.x + p2.x) / Rational(2, 1)
        cy = (p1.y + p2.y) / Rational(2, 1)
        center = Point(cx, cy)
        r_sq = Point.squared_distance(p1, center)
        return Circle.from_squared_radius(center, r_sq)
    if n > 3: raise ValueError("Circumcircle is defined for at most 3 points")

    p1, p2, p3 = points
    x1, y1 = p1.x, p1.y
    x2, y2 = p2.x, p2.y
    x3, y3 = p3.x, p3.y

    det = Rational(2, 1) * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))

    if det.is_zero():
        pairs = [(p1, p2), (p1, p3), (p2, p3)]
        far_p1, far_p2 = max(pairs, key=lambda pr: Point.squared_distance(pr[0], pr[1]))
        return circumcircle([far_p1, far_p2])

    x1_sq_y1_sq = x1 * x1 + y1 * y1
    x2_sq_y2_sq = x2 * x2 + y2 * y2
    x3_sq_y3_sq = x3 * x3 + y3 * y3
    cx = (x1_sq_y1_sq * (y2 - y3) + x2_sq_y2_sq * (y3 - y1) + x3_sq_y3_sq * (y1 - y2)) / det
    cy = (x1_sq_y1_sq * (x3 - x2) + x2_sq_y2_sq * (x1 - x3) + x3_sq_y3_sq * (x2 - x1)) / det
    center = Point(cx, cy)
    r_sq = Point.squared_distance(p1, center)
    return Circle.from_squared_radius(center, r_sq)


def minimum_enclosing_circle(points: list[Point]) -> Circle:
    """Return the exact minimum enclosing circle of a nonempty point set.

    Use circle.on_circle(p) to identify boundary points. Empty input raises ValueError.

    Time Complexity:
        Expected O(n), worst case O(n**3)

    Space Complexity:
        O(n)

    Examples:
        >>> circle = minimum_enclosing_circle([Point(0, 0), Point(4, 0), Point(2, 1)])
        >>> circle.center == Point(2, 0) and circle.on_circle(Point(4, 0))
        True
    """
    shuffled = points.copy()
    random.shuffle(shuffled)
    return incremental_circle(shuffled, lambda p: Circle(p, 0),
                             lambda a, b: circumcircle([a, b]), lambda a, b, c: circumcircle([a, b, c]), Circle.contains)


class AffineTransform(AffineMap[Rational]):
    """Map (x, y) to (a*x + b*y + tx, c*x + d*y + ty).

    Defaults to the identity. Compose with @, applying the right operand first.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> move = AffineTransform.translation(3, 1) @ AffineTransform.rotation90()
        >>> move(Point(2, 1)) == Point(2, 3)
        True
    """

    __slots__ = ()
    _scalar = staticmethod(Rational.from_finite)

    def __call__(self, p: Coordinates[Rational | int]) -> Point:
        """Transform a point, including the translation."""
        return Point(self.a * p.x + self.b * p.y + self.tx, self.c * p.x + self.d * p.y + self.ty)

    def apply_vector(self, v: Coordinates[Rational | int]) -> Point:
        """Transform a displacement, omitting the translation."""
        return Point(self.a * v.x + self.b * v.y, self.c * v.x + self.d * v.y)

    def inverse(self) -> AffineTransform:
        """Return the inverse. Singular maps raise ValueError."""
        det = self.determinant()
        if not det:
            raise ValueError('singular affine transform')
        return AffineTransform(
            self.d / det,
            -self.b / det,
            -self.c / det,
            self.a / det,
            (self.b * self.ty - self.d * self.tx) / det,
            (self.c * self.tx - self.a * self.ty) / det,
        )


class Line:
    """Directed infinite line through two distinct points.

    Space Complexity:
        O(1)

    Examples:
        >>> line = Line(Point(1, 2), Point(4, 6))
        >>> line.direction() == Point(3, 4)
        True
    """
    __slots__ = ('start', 'end')

    def __init__(self, start: Point, end: Point):
        if start == end:
            raise ValueError("line endpoints must be distinct")
        self.start = start
        self.end = end

    def direction(self) -> Point:
        """Return end minus start."""
        return self.end - self.start


class Segment:
    """Closed segment, including a single point for coincident endpoints.

    Space Complexity:
        O(1)

    Examples:
        >>> Segment(Point(0, 0), Point(2, 0)).contains(Point(1, 0))
        True
    """
    __slots__ = ('start', 'end')

    def __init__(self, start: Point, end: Point):
        self.start = start
        self.end = end

    def direction(self) -> Point:
        """Return end minus start."""
        return self.end - self.start

    @property
    def slope(self) -> Rational:
        """Signed infinity for vertical segments. A single point raises ValueError."""
        d = self.direction()
        return d.y / d.x

    def contains(self, point: Point) -> bool:
        """Return whether the point lies on the closed segment."""
        return _on_segment(self.start, self.end, point)

    def intersects(self, other: Segment) -> bool:
        """Return whether two closed segments intersect."""
        a, b, c, d = self.start, self.end, other.start, other.end
        if max(min(a.x, b.x), min(c.x, d.x)) > min(max(a.x, b.x), max(c.x, d.x)):
            return False
        if max(min(a.y, b.y), min(c.y, d.y)) > min(max(a.y, b.y), max(c.y, d.y)):
            return False
        return orient(a, b, c) * orient(a, b, d) <= 0 and orient(c, d, a) * orient(c, d, b) <= 0


def orient(a: Point, b: Point, c: Point) -> int:
    """Return +1 for left, -1 for right, 0 for collinear.

    Time Complexity:
        O(1)

    Examples:
        >>> orient(Point(0, 0), Point(2, 0), Point(0, 2))
        1
    """
    # Compare the two products after clearing positive denominators.
    # Avoid constructing or reducing any intermediate Rational objects.
    ax, ay, bx, by, cx, cy = a.x, a.y, b.x, b.y, c.x, c.y
    ux = bx.num * ax.den - ax.num * bx.den
    uy = by.num * ay.den - ay.num * by.den
    vx = cx.num * ax.den - ax.num * cx.den
    vy = cy.num * ay.den - ay.num * cy.den
    left = ux * vy * by.den * cx.den
    right = uy * vx * bx.den * cy.den
    return (left > right) - (left < right)


def ccw(a: Point, b: Point, c: Point) -> int:
    """Classify a turn or a collinear point behind, on, or beyond a-b.

    Time Complexity:
        O(1)

    Examples:
        >>> ccw(Point(0, 0), Point(2, 0), Point(3, 0)) == ONLINE_FRONT
        True
    """
    turn = orient(a, b, c)
    if turn:
        return turn
    ab, ac = b - a, c - a
    if ab * ac < 0:
        return ONLINE_BACK
    return ONLINE_FRONT if ac * ac > ab * ab else ON_SEGMENT


def is_parallel(a: Line | Segment, b: Line | Segment) -> bool:
    """Test whether the direction vectors have zero cross product.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> is_parallel(axis, Line(Point(0, 2), Point(3, 2)))
        True
    """
    return a.direction() @ b.direction() == 0


def is_orthogonal(a: Line | Segment, b: Line | Segment) -> bool:
    """Test whether the direction vectors have zero dot product.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> is_orthogonal(axis, Line(Point(1, 0), Point(1, 2)))
        True
    """
    return a.direction() * b.direction() == 0


def _on_segment(a: Point, b: Point, p: Point) -> bool:
    return (min(a.x, b.x) <= p.x <= max(a.x, b.x)
            and min(a.y, b.y) <= p.y <= max(a.y, b.y)
            and orient(a, b, p) == 0)


def is_convex_polygon(points: list[Point], allow_collinear: bool = True, *,
                      allow_degenerate: bool = False) -> bool:
    """Test a simple cyclic polygon for convexity in either orientation.

    Supply at least three vertices without a closing duplicate. Collinear
    turns are allowed by default. An entirely collinear polygon also needs
    allow_degenerate=True. Self-intersections are not checked.

    Time Complexity:
        O(n)

    Examples:
        >>> is_convex_polygon([Point(0, 0), Point(2, 0), Point(0, 2)])
        True
    """
    return consistent_turns(points, orient, allow_collinear, allow_degenerate)


def contains_point_in_polygon(points: list[Point], point: Point) -> int:
    """Classify a point as outside (0), boundary (1), or inside (2).

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> contains_point_in_polygon(triangle, Point(1, 1)) == POINT_INSIDE_POLYGON
        True
    """
    inside = False
    for i, b in enumerate(points):
        a = points[i - 1]
        if _on_segment(a, b, point):
            return POINT_ON_POLYGON
        if (a.y > point.y) != (b.y > point.y):
            if (orient(a, b, point) > 0) == (b.y > a.y):
                inside = not inside
    return POINT_INSIDE_POLYGON if inside else POINT_OUTSIDE_POLYGON


def contains_point_in_convex_polygon(points: list[Point], point: Point) -> int:
    """Classify a point as outside (0), boundary (1), or inside (2).

    Supply strictly convex vertices in either cyclic order without a closing
    duplicate. Empty, singleton and two-point hulls are also supported.

    Time Complexity:
        O(log n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> contains_point_in_convex_polygon(triangle, Point(2, 0)) == POINT_ON_POLYGON
        True
    """
    return locate_convex(points, point, orient, _on_segment)


def cross_point(first: Line | Segment, second: Line | Segment) -> Point:
    """Return the unique intersection of two supporting lines.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> vertical = Line(Point(2, 1), Point(2, 2))
        >>> cross_point(axis, vertical) == Point(2, 0)
        True
    """
    u, v = first.direction(), second.direction()
    det = u @ v
    if not det:
        raise ValueError('no unique intersection')
    return first.start + u.scale(((second.start - first.start) @ v) / det)


def segment_intersection(first: Segment, second: Segment) -> Point | Segment | None:
    """Return a single point, a closed overlap in lexical order, or None.

    Time Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> vertical = Segment(Point(1, -1), Point(1, 1))
        >>> segment_intersection(base, vertical) == Point(1, 0)
        True
    """
    if not first.intersects(second):
        return None
    if not is_parallel(first, second):
        return cross_point(first, second)
    a, b = sorted((first.start, first.end))
    c, d = sorted((second.start, second.end))
    lo, hi = max(a, c), min(b, d)
    return lo if lo == hi else Segment(lo, hi)


def projection(line: Line | Segment, point: Point) -> Point:
    """Project onto a nondegenerate supporting line.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> projection(axis, Point(2, 3)) == Point(2, 0)
        True
    """
    d = line.direction()
    if d.is_zero():
        raise ValueError('line endpoints must be distinct')
    return line.start + d.scale(((point - line.start) * d) / d.norm2())


def reflection(line: Line | Segment, point: Point) -> Point:
    """Reflect a point across a supporting line.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> reflection(axis, Point(2, 3)) == Point(2, -3)
        True
    """
    return projection(line, point).scale(2) - point


def squared_distance_lp(line: Line | Segment, point: Point) -> Rational:
    """Return the squared distance from a point to a supporting line.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> squared_distance_lp(axis, Point(1, 3))
        Rational(9, 1)
    """
    d = line.direction()
    if d.is_zero():
        raise ValueError('line endpoints must be distinct')
    area = d @ (point - line.start)
    return area * area / d.norm2()


def squared_distance_sp(segment: Segment, point: Point) -> Rational:
    """Return the squared distance from a point to a closed segment.

    Time Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> squared_distance_sp(base, Point(5, 4))
        Rational(25, 1)
    """
    d = segment.direction()
    if (point - segment.start) * d <= 0:
        return Point.squared_distance(segment.start, point)
    if (point - segment.end) * d >= 0:
        return Point.squared_distance(segment.end, point)
    return squared_distance_lp(segment, point)


def squared_distance_ss(a: Segment, b: Segment) -> Rational:
    """Return the squared distance between two closed segments.

    Time Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> squared_distance_ss(base, Segment(Point(0, 2), Point(2, 2)))
        Rational(4, 1)
    """
    if a.intersects(b):
        return Rational(0)
    return min(squared_distance_sp(a, b.start), squared_distance_sp(a, b.end),
               squared_distance_sp(b, a.start), squared_distance_sp(b, a.end))


def polygon_signed_area(points: list[Point]) -> Rational:
    """Return the signed area, positive for CCW order.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_signed_area(triangle[::-1])
        Rational(-6, 1)
    """
    area = Rational(0)
    for i, p in enumerate(points):
        area += points[i - 1] @ p
    return area / 2


def polygon_area(points: list[Point]) -> Rational:
    """Return the area of a simple polygon.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_area(triangle)
        Rational(6, 1)
    """
    return abs(polygon_signed_area(points))


def polygon_centroid(points: list[Point]) -> Point:
    """Return the area centroid of a simple polygon of nonzero area.

    Time Complexity:
        O(n)

    Examples:
        >>> points = [Point(0, 0), Point(3, 0), Point(0, 6)]
        >>> polygon_centroid(points) == Point(1, 2)
        True
    """
    center = Point(0, 0)
    area2 = Rational(0)
    for i, b in enumerate(points):
        a = points[i - 1]
        w = a @ b
        center += (a + b).scale(w)
        area2 += w
    if not area2:
        raise ValueError('zero area')
    return center.scale(1 / (3 * area2))


def convex_cut(points: list[Point], line: Line | Segment) -> list[Point]:
    """Clip a convex polygon to the closed left half-plane of a directed line.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> line = Line(Point(2, 1), Point(2, 0))  # Keep x >= 2.
        >>> polygon_area(convex_cut(triangle, line))
        Rational(3, 2)
    """
    if line.start == line.end:
        raise ValueError('line endpoints must be distinct')
    if not points:
        return []
    result: list[Point] = []
    prev = points[-1]
    side = orient(line.start, line.end, prev)
    for p in points:
        current = orient(line.start, line.end, p)
        if side * current < 0:
            result.append(cross_point(Line(prev, p), line))
        if current >= 0:
            result.append(p)
        prev, side = p, current
    # A segment is traversed twice when used as a degenerate polygon.
    vertices = [p for i, p in enumerate(result) if i == 0 or p != result[i - 1]]
    if len(vertices) > 1 and vertices[0] == vertices[-1]:
        vertices.pop()
    return vertices


def circle_relation(a: Circle, b: Circle) -> int:
    """Return 0 for containment, 1/3 for internal/external touch, 2 for crossing, 4 for separation.

    Concentric circles return 0. Point contact takes precedence as external.

    Time Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency
        3
    """
    d2 = Point.squared_distance(a.center, b.center)
    if not d2:
        return 0
    x, y = a.radius_squared, b.radius_squared
    delta = d2 - x - y
    test = delta * delta - 4 * x * y
    if test < 0:
        return 2
    if delta >= 0:
        return 3 if test == 0 else 4
    return 1 if test == 0 else 0


def convex_polygon_diameter(points: list[Point]) -> tuple[int, int, Rational]:
    """Return two original indices and their squared distance on a nonempty convex polygon.

    Both cyclic orders, consecutive duplicates and collinear edges are supported.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> i, j, distance2 = convex_polygon_diameter(triangle)
        >>> sorted((i, j)), distance2
        ([1, 2], Rational(25, 1))
    """
    if not points:
        raise ValueError('points must not be empty')
    ids = [i for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
    if len(ids) > 1 and points[ids[0]] == points[ids[-1]]:
        ids.pop()
    if polygon_signed_area(points) < 0:
        ids.reverse()
    poly = [points[k] for k in ids]
    n = len(poly)
    i = min(range(n), key=poly.__getitem__)
    j = max(range(n), key=poly.__getitem__)

    def advance(a: int, b: int, c: int, d: int) -> bool:
        return (poly[b] - poly[a]) @ (poly[d] - poly[c]) >= 0

    pairs = caliper_pairs(n, i, j, advance)
    u, v = max(pairs, key=lambda pair: Point.squared_distance(poly[pair[0]], poly[pair[1]]))
    return ids[u], ids[v], Point.squared_distance(poly[u], poly[v])


def minkowski_sum(first: list[Point], second: list[Point]) -> list[Point]:
    """Return the convex Minkowski sum in CCW order from its lexicographic minimum.

    Both operands must be convex in cyclic order. Either orientation, boundary
    points, singletons, segments and empty sets are supported.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> hull = minkowski_sum(triangle, triangle)
        >>> len(hull), Point(8, 0) in hull
        (3, True)
    """
    return merge_convex_edges(first, second, orient, Point(0, 0))


def convex_polygon_intersection(first: list[Point], second: list[Point]) -> list[Point]:
    """Intersect two closed convex polygons in linear time.

    Supply cyclic vertices in either orientation. Points, segments, empty
    sets and repeated closing vertices are valid. Return the strict boundary
    from the lexicographic minimum in the first polygon's orientation.

    Time Complexity:
        O(n + m) rational operations

    Space Complexity:
        O(n + m)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> inner = [Point(0, 0), Point(1, 0), Point(0, 2)]
        >>> polygon_area(convex_polygon_intersection(triangle, inner))
        Rational(1, 1)
    """

    def inside_chain(chain: list[Point], lower: list[Point], upper: list[Point]) -> list[Point]:
        # Lexicographic order acts like a sweep along x + epsilon*y, so even
        # vertical edges have a unique active interval.
        result: list[Point] = []
        i = j = 0
        for p in chain:
            if p < lower[0]:
                continue
            if lower[-1] < p:
                break
            while lower[i + 1] < p:
                i += 1
            while upper[j + 1] < p:
                j += 1
            if orient(lower[i], lower[i + 1], p) >= 0 and orient(upper[j], upper[j + 1], p) <= 0:
                result.append(p)
        return result

    def chain_crossings(first: list[Point], second: list[Point]) -> list[Point]:
        # Endpoints on the other boundary, including overlapping edges, were
        # already handled by inside_chain. Only strict crossings remain.
        result: list[Point] = []
        i = j = 0
        while i + 1 < len(first) and j + 1 < len(second):
            a, b = first[i], first[i + 1]
            c, d = second[j], second[j + 1]
            if (
                a < d
                and c < b
                and orient(a, b, c) * orient(a, b, d) < 0
                and orient(c, d, a) * orient(c, d, b) < 0
            ):
                result.append(cross_point(Line(a, b), Line(c, d)))
            if b < d:
                i += 1
            else:
                j += 1
        return result

    if not first or not second:
        return []
    a, b = canonical_polygon(first, orient), canonical_polygon(second, orient)
    if len(a) == 1:
        return a if contains_point_in_convex_polygon(b, a[0]) else []
    if len(b) == 1:
        return b if contains_point_in_convex_polygon(a, b[0]) else []

    def chains(poly: list[Point]) -> tuple[list[Point], list[Point]]:
        k = max(range(len(poly)), key=poly.__getitem__)
        return poly[: k + 1], [poly[0]] + poly[: k - 1 : -1]

    left, right = chains(a), chains(b)
    runs = [inside_chain(chain, *right) for chain in left]
    runs.extend(inside_chain(chain, *left) for chain in right)
    runs.extend(chain_crossings(u, v) for u in left for v in right)
    # A constant number of sorted runs. The hull pass drops duplicate
    # contacts and all intermediate points on shared edges.
    points = list(merge(*runs))
    ids = build_hull_indices(points, range(len(points)), orient, False)
    result = [points[i] for i in ids]
    if len(result) >= 3:
        for i in range(2, len(first)):
            turn = orient(first[0], first[i - 1], first[i])
            if turn:
                if turn < 0:
                    result[1:] = result[:0:-1]
                break
    return result


def half_plane_intersection(lines: list[Line]) -> list[Point] | None:
    """Intersect closed left half-planes of directed lines.

    Return strict CCW vertices from the lexicographic minimum, [] for empty,
    one or two points for a point or segment, and None for an unbounded set.
    To clip to a box, include its four CCW sides.

    Time Complexity:
        O(n log n) rational operations

    Space Complexity:
        O(n)

    Examples:
        >>> a, b, c = Point(0, 0), Point(4, 0), Point(0, 3)
        >>> region = half_plane_intersection([Line(a, b), Line(b, c), Line(c, a)])
        >>> len(region)
        3
    """

    def upper_envelope(lines: list[tuple[Rational, Rational]]) -> list[tuple[Rational, Rational, Rational]]:
        # Entries are (left endpoint, slope, intercept) of max(m*x + b).
        stack: list[tuple[Rational, Rational, Rational]] = []
        for m, b in sorted(lines):
            if stack and stack[-1][1] == m:
                stack.pop()  # equal slopes arrive in increasing intercept order
            while stack:
                start, prev, offset = stack[-1]
                x = (offset - b) / (m - prev)
                if x > start:
                    break
                stack.pop()
            else:
                x = Rational(-1, 0)
            stack.append((x, m, b))
        return stack

    lo, hi = Rational(-1, 0), Rational(1, 0)
    lower: list[tuple[Rational, Rational]] = []
    negative_upper: list[tuple[Rational, Rational]] = []
    for line in lines:
        a, d = line.start, line.direction()
        if not d.x:
            if d.y > 0:
                hi = min(hi, a.x)
            elif d.y < 0:
                lo = max(lo, a.x)
            else:
                raise ValueError("line endpoints must be distinct")
            continue
        m = d.y / d.x
        b = a.y - m * a.x
        if d.x > 0:
            lower.append((m, b))
        else:
            negative_upper.append((-m, -b))
    if lo > hi:
        return []
    if not lower or not negative_upper:
        return None

    bottom, top = upper_envelope(lower), upper_envelope(negative_upper)
    # Feasible x satisfy max(lower) + max(-upper) <= 0. The sum is the
    # maximum of the affine pieces visited in this merge, globally.
    i = j = 0
    while True:
        m, b = bottom[i][1] + top[j][1], bottom[i][2] + top[j][2]
        if m > 0:
            hi = min(hi, -b / m)
        elif m < 0:
            lo = max(lo, -b / m)
        elif b > 0:
            return []
        if lo > hi:
            return []
        if i + 1 == len(bottom) and j + 1 == len(top):
            break
        if j + 1 == len(top) or i + 1 < len(bottom) and bottom[i + 1][0] <= top[j + 1][0]:
            i += 1
        else:
            j += 1
    if lo.is_inf() or hi.is_inf():
        return None

    vertices: list[Point] = []
    for sign, chain in ((1, bottom), (-1, top)):
        for k, (start, slope, offset) in enumerate(chain):
            end = chain[k + 1][0] if k + 1 < len(chain) else hi
            if start <= hi and end >= lo:
                x = max(lo, start)
                vertices.append(Point(x, sign * (slope * x + offset)))
                if end >= hi:
                    vertices.append(Point(hi, sign * (slope * hi + offset)))
                    break
    return [vertices[k] for k in convex_hull(vertices)]


def squared_convex_polygon_distance(first: list[Point], second: list[Point]) -> Rational:
    """Return the exact squared minimum distance between two closed convex polygons.

    Supply vertices in cyclic order. Points and segments are valid. Empty
    operands raise ValueError. Intersections and containment give zero.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> other = [Point(6, 0), Point(8, 0), Point(6, 2)]
        >>> squared_convex_polygon_distance(triangle, other)
        Rational(4, 1)
    """
    diff = minkowski_sum(first, [-p for p in second])
    if not diff:
        raise ValueError("expected two nonempty polygons")
    origin = Point(0, 0)
    if contains_point_in_convex_polygon(diff, origin) != POINT_OUTSIDE_POLYGON:
        return Rational(0)
    return min(squared_distance_sp(Segment(diff[i - 1], p), origin) for i, p in enumerate(diff))


class ConvexPolygon(ConvexQueries[Point]):
    """Index a strict convex polygon for tangent and maximum dot product queries.

    Supply nonempty vertices in either cyclic order without a closing duplicate.
    Indices refer to the input. Construction takes O(n), queries O(log n).

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon = ConvexPolygon(triangle)
        >>> polygon.max_dot(Point(1, 1))
        Rational(4, 1)
    """

    __slots__ = ('_original',)

    def __init__(self, points: list[Point]):
        super().__init__(points, orient, Point(0, 0))
        self._original = points.copy()

    def max_dot_index(self, direction: Point) -> int:
        """Return one index maximizing the dot product with direction."""
        return self._support(direction.rotate90())

    def max_dot(self, direction: Point) -> Rational:
        """Return the maximum dot product with direction."""
        return self._original[self.max_dot_index(direction)] * direction

    def line_intersection(self, line: Line) -> list[Point]:
        """Return the endpoints of the intersection in directed line order.

        A miss gives [], a point contact one point, and an overlapping
        edge both endpoints. The line must have distinct endpoints.

        Time Complexity:
            O(log n)
        """
        a, b = line.start, line.end
        hits = [p if p is q else cross_point(line, Line(p, q)) for p, q in self._line_contacts(a, b)]
        return sorted(hits, reverse=b < a)


def squared_convex_polygon_width(points: list[Point]) -> Rational:
    """Return the minimum squared width of a nonempty convex polygon in cyclic order.

    Points and segments have width zero.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> squared_convex_polygon_width(triangle)
        Rational(144, 25)
    """
    poly = canonical_polygon(points, orient)
    if not poly:
        raise ValueError("empty polygon")
    if len(poly) < 3:
        return Rational(0)
    return min(
        height * height / d.norm2() for _, d, _, _, height in box_supports(poly, Point.dot, Point.cross)
    )


def minimum_bounding_rectangle(points: list[Point]) -> list[Point]:
    """Return the CCW corners of a minimum-area rectangle enclosing a convex polygon.

    Supply vertices in either cyclic order. For an empty, singleton or
    collinear input return its distinct extreme points in lexicographic order.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> len(minimum_bounding_rectangle(triangle))
        4
    """
    poly = canonical_polygon(points, orient)
    if len(poly) < 3:
        return poly
    a, d, left, right, height = min(
        box_supports(poly, Point.dot, Point.cross),
        key=lambda t: (t[3] - t[2]) * t[4] / t[1].norm2(),
    )
    scale = d.norm2()
    p = a + d.scale(left / scale)
    q = a + d.scale(right / scale)
    offset = d.rotate90().scale(height / scale)
    return [p, q, q + offset, p + offset]


__all__ = [
    'AffineTransform',
    'CLOCKWISE',
    'COUNTER_CLOCKWISE',
    'Circle',
    'ConvexPolygon',
    'Line',
    'ONLINE_BACK',
    'ONLINE_FRONT',
    'ON_SEGMENT',
    'POINT_INSIDE_POLYGON',
    'POINT_ON_POLYGON',
    'POINT_OUTSIDE_POLYGON',
    'Point',
    'Segment',
    'argsort',
    'ccw',
    'circle_relation',
    'circumcircle',
    'contains_point_in_convex_polygon',
    'contains_point_in_polygon',
    'convex_cut',
    'convex_hull',
    'convex_polygon_diameter',
    'convex_polygon_intersection',
    'cross_point',
    'half_plane_intersection',
    'is_convex_polygon',
    'is_orthogonal',
    'is_parallel',
    'minimum_bounding_rectangle',
    'minimum_enclosing_circle',
    'minkowski_sum',
    'orient',
    'polygon_area',
    'polygon_centroid',
    'polygon_signed_area',
    'projection',
    'reflection',
    'segment_intersection',
    'squared_convex_polygon_distance',
    'squared_convex_polygon_width',
    'squared_distance_lp',
    'squared_distance_sp',
    'squared_distance_ss',
]
