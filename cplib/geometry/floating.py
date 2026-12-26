#!/usr/bin/env python3

from __future__ import annotations

from fractions import Fraction
from math import acos, atan2, cos, fabs, fsum, hypot, isfinite, pi, sin, sqrt
from random import Random
from typing import TypeAlias

from cplib.datastructure.dsu import DisjointSetUnion
from cplib.geometry.rational import (
    Line as RationalLine,
    Point as RationalPoint,
    convex_polygon_intersection as rational_polygon_intersection,
    cross_point as rational_cross_point,
    half_plane_intersection as rational_half_planes,
)
from cplib.mathematics.rational import Rational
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


EPS = 1e-10

COUNTER_CLOCKWISE = 1
CLOCKWISE = -1
ONLINE_BACK = 2
ONLINE_FRONT = -2
ON_SEGMENT = 0

POINT_OUTSIDE_POLYGON = 0
POINT_ON_POLYGON = 1
POINT_INSIDE_POLYGON = 2


def set_eps(eps: float) -> None:
    """Set the module-wide tolerance for floating-point geometry.

    Args:
        eps: Finite, non-negative absolute tolerance. Zero requests exact
            scalar comparisons. Point and boundary checks use distances.
            Orientation and ray-crossing signs use the represented coordinates.

    Returns:
        None.

    Raises:
        ValueError: If eps is negative or non-finite. The setting is unchanged.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> previous = get_eps()
        >>> set_eps(1e-6)
        >>> sgn(1e-7)
        0
        >>> set_eps(previous)
    """
    if not isfinite(eps) or eps < 0.0:
        raise ValueError('eps must be finite and non-negative')
    globals()['EPS'] = float(eps)


def get_eps() -> float:
    """Return the current module-wide floating-point tolerance.

    Args:
        None.

    Returns:
        Current tolerance.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> equals(0.0, get_eps() / 2)
        True
    """
    return float(EPS)


def sgn(x: float, eps: float | None = None) -> int:
    """Return the sign of ``x`` under a tolerance.

    Args:
        x: Value to classify; signed infinities are allowed, NaN is not.
        eps: Finite, non-negative tolerance. If omitted, ``EPS`` is used.

    Returns:
        1 if x > eps, -1 if x < -eps, and 0 when -eps <= x <= eps.

    Raises:
        ValueError: If x is NaN or the specified eps is negative or non-finite.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> sgn(1e-12, eps=1e-10)
        0
        >>> sgn(-2.0, eps=1e-10)
        -1
    """
    if eps is None:
        eps = EPS
    elif not isfinite(eps) or eps < 0.0:
        raise ValueError('eps must be finite and non-negative')
    if x > eps:
        return 1
    if x < -eps:
        return -1
    if x != x:
        raise ValueError('cannot classify NaN')
    return 0


def equals(a: float, b: float, eps: float | None = None) -> bool:
    """Return whether two floating-point values are equal under tolerance.

    Args:
        a: First value.
        b: Second value.
        eps: Finite, non-negative tolerance. If omitted, ``EPS`` is used.

    Returns:
        True if a and b are equal or differ by at most eps. Equal signed
        infinities compare equal; NaN compares unequal to every value.

    Raises:
        ValueError: If the specified eps is negative or non-finite.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> equals(1.0, 1.0 + 1e-12, eps=1e-10)
        True
    """
    if eps is None:
        eps = EPS
    elif not isfinite(eps) or eps < 0.0:
        raise ValueError('eps must be finite and non-negative')
    return a == b or -eps <= a - b <= eps


class Point:
    """2D point or vector with floating-point coordinates.

    Attributes:
        x: Finite x-coordinate for geometric algorithms.
        y: Finite y-coordinate for geometric algorithms.

    Space Complexity:
        O(1)

    Examples:
        >>> p = Point(1.0, 2.0)
        >>> q = Point(3.0, 4.0)
        >>> p * q
        11.0
        >>> p @ q
        -2.0
    """

    __slots__ = ('x', 'y')

    def __init__(self, x: float, y: float) -> None:
        """Initialize a point.

        Args:
            x: X-coordinate.
            y: Y-coordinate.

        Returns:
            None.

        Time Complexity:
            O(1)
        """
        self.x = float(x)
        self.y = float(y)

    def __add__(self, other: 'Point') -> 'Point':
        """Return vector addition.

        Args:
            other: Point to add.

        Returns:
            Sum of the two vectors.
        """
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: 'Point') -> 'Point':
        """Return vector subtraction.

        Args:
            other: Point to subtract.

        Returns:
            Difference of the two vectors.
        """
        return Point(self.x - other.x, self.y - other.y)

    def __neg__(self) -> 'Point':
        """Return the negated vector.

        Args:
            None.

        Returns:
            Negated vector.
        """
        return Point(-self.x, -self.y)

    def __eq__(self, other: object) -> bool:
        """Return whether two points are equal under ``EPS``.

        Args:
            other: Object to compare.

        Returns:
            True if both coordinates are equal under tolerance.
        """
        if not isinstance(other, Point):
            return NotImplemented
        return equals(self.x, other.x) and equals(self.y, other.y)

    def __lt__(self, other: 'Point') -> bool:
        """Return lexicographic comparison under exact float ordering.

        Args:
            other: Point to compare with.

        Returns:
            True if this point is lexicographically smaller.
        """
        if self.x != other.x:
            return self.x < other.x
        return self.y < other.y

    def __mul__(self, other: 'Point') -> float:
        """Return the dot product.

        Args:
            other: Vector to multiply with.

        Returns:
            Dot product.
        """
        return self.x * other.x + self.y * other.y

    def __matmul__(self, other: 'Point') -> float:
        """Return the cross product.

        Args:
            other: Vector to multiply with.

        Returns:
            Signed 2D cross product.
        """
        return self.x * other.y - self.y * other.x

    def __repr__(self) -> str:
        return f"Point({self.x!r}, {self.y!r})"

    def rotate(self, theta: float) -> Point:
        """Rotate counterclockwise by theta radians."""
        c, s = cos(theta), sin(theta)
        return Point(c * self.x - s * self.y, s * self.x + c * self.y)

    def rotate90(self) -> Point:
        """Rotate counterclockwise by a quarter turn."""
        return Point(-self.y, self.x)

    def normalized(self) -> Point:
        """Return a unit vector. Zero has no direction."""
        length = self.abs()
        if not length:
            raise ValueError('expected a nonzero vector')
        return Point(self.x / length, self.y / length)

    def arg(self) -> float:
        """Return the polar angle in (-pi, pi], assigning zero to the origin."""
        if self.y == 0.0:
            return pi if self.x < 0.0 else 0.0
        return atan2(self.y, self.x)

    def scale(self, k: float) -> 'Point':
        """Return this vector multiplied by a scalar.

        Args:
            k: Scalar multiplier.

        Returns:
            Scaled vector.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return Point(self.x * k, self.y * k)

    def norm2(self) -> float:
        """Return the squared Euclidean norm.

        Args:
            None.

        Returns:
            Squared norm.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return self.x * self.x + self.y * self.y

    def abs(self) -> float:
        """Return the Euclidean norm.

        Args:
            None.

        Returns:
            Euclidean norm.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return hypot(self.x, self.y)

    @staticmethod
    def dot(p1: 'Point', p2: 'Point') -> float:
        """Return the dot product of two vectors.

        Args:
            p1: First vector.
            p2: Second vector.

        Returns:
            Dot product.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return p1.x * p2.x + p1.y * p2.y

    @staticmethod
    def cross(p1: 'Point', p2: 'Point') -> float:
        """Return the cross product of two vectors.

        Args:
            p1: First vector.
            p2: Second vector.

        Returns:
            Signed 2D cross product.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return p1.x * p2.y - p1.y * p2.x

    @staticmethod
    def squared_distance(p1: 'Point', p2: 'Point') -> float:
        """Return the squared distance between two points.

        Args:
            p1: First point.
            p2: Second point.

        Returns:
            Squared Euclidean distance.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return (p1 - p2).norm2()


class AffineTransform(AffineMap[float]):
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
    _scalar = staticmethod(float)

    def __call__(self, p: Coordinates[float]) -> Point:
        """Transform a point, including the translation."""
        return Point(self.a * p.x + self.b * p.y + self.tx, self.c * p.x + self.d * p.y + self.ty)

    def apply_vector(self, v: Coordinates[float]) -> Point:
        """Transform a displacement, omitting the translation."""
        return Point(self.a * v.x + self.b * v.y, self.c * v.x + self.d * v.y)

    def determinant(self) -> float:
        """Return the area multiplier, recovering cancellation in the two products."""
        left, right = self.a * self.d, self.b * self.c
        det = left - right
        if fabs(det) > 1e-15 * (fabs(left) + fabs(right)):
            return det
        return float(Fraction(self.a) * Fraction(self.d) - Fraction(self.b) * Fraction(self.c))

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

    @classmethod
    def rotation(cls, angle: float) -> AffineTransform:
        """Rotate counterclockwise about the origin by angle radians."""
        x, y = cos(angle), sin(angle)
        return cls(x, -y, y, x)


class Line:
    """Directed line represented by two points.

    Attributes:
        start: First point on the line.
        end: Second point on the line.

    Notes:
        Operations on the supporting infinite line require distinct
        endpoints. Segment subclasses may have coincident endpoints and
        then represent a single point.

    Space Complexity:
        O(1)

    Examples:
        >>> line = Line(Point(1, 2), Point(4, 6))
        >>> line.direction() == Point(3, 4)
        True
    """

    __slots__ = ('start', 'end')

    def __init__(self, start: Point, end: Point) -> None:
        """Initialize a directed line.

        Args:
            start: First point on the line.
            end: Second point on the line.

        Returns:
            None.

        Time Complexity:
            O(1)
        """
        self.start = start
        self.end = end

    def direction(self) -> Point:
        """Return the direction vector.

        Args:
            None.

        Returns:
            ``end - start``.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return self.end - self.start


class Segment(Line):
    """Line segment represented by two endpoints.

    Attributes:
        start: First endpoint.
        end: Second endpoint.

    Space Complexity:
        O(1)

    Examples:
        >>> Segment(Point(0, 0), Point(2, 0)).contains(Point(1, 0))
        True
    """

    def intersects(self, other: Segment) -> bool:
        """Test for contact or crossing with another closed segment."""
        return intersect(self, other)

    def contains(self, point: Point) -> bool:
        """Return whether a point lies on this segment.

        Args:
            point: Point to test.

        Returns:
            True if the point is on the segment under ``EPS``. For coincident
            endpoints, use coordinate-wise point equality under ``EPS``.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        if self.start.x == self.end.x and self.start.y == self.end.y:
            return point == self.start
        return _on_segment(self.start, self.end, point)


class Circle:
    """Circle with floating-point center and radius.

    Attributes:
        center: Center point.
        radius: Radius.

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0.0, 0.0), 2.0)
        >>> (circle.center.x, circle.radius)
        (0.0, 2.0)
    """

    __slots__ = ('center', 'radius')

    def __init__(self, center: Point, radius: float) -> None:
        """Initialize a circle.

        Args:
            center: Center point.
            radius: Finite, non-negative radius.

        Returns:
            None.

        Raises:
            ValueError: If radius is negative or non-finite.

        Time Complexity:
            O(1)
        """
        if not isfinite(radius) or radius < 0.0:
            raise ValueError('radius must be finite and non-negative')
        self.center = center
        self.radius = float(radius)

    def contains(self, point: Point) -> bool:
        """Return whether the closed disk contains the point under EPS."""
        return distance_pp(self.center, point) <= self.radius + EPS

    def on_circle(self, point: Point) -> bool:
        """Return whether the point is on the circumference under EPS."""
        return equals(distance_pp(self.center, point), self.radius)


LineLike: TypeAlias = Line | Segment


def dot(p1: Point, p2: Point) -> float:
    """Return the dot product of two vectors.

    Args:
        p1: First vector.
        p2: Second vector.

    Returns:
        Dot product.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> dot(Point(1, 2), Point(3, 4))
        11.0
    """
    return Point.dot(p1, p2)


def cross(p1: Point, p2: Point) -> float:
    """Return the cross product of two vectors.

    Args:
        p1: First vector.
        p2: Second vector.

    Returns:
        Signed 2D cross product.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> cross(Point(1, 2), Point(3, 4))
        -2.0
    """
    return Point.cross(p1, p2)


def norm2(p: Point) -> float:
    """Return the squared Euclidean norm of a vector.

    Args:
        p: Input vector.

    Returns:
        Squared norm.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> norm2(Point(3, 4))
        25.0
    """
    return p.norm2()


def abs(p: Point) -> float:
    """Return the Euclidean norm of a vector.

    Args:
        p: Input vector.

    Returns:
        Euclidean norm.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> abs(Point(3, 4))
        5.0
    """
    return p.abs()


def orient(a: Point, b: Point, c: Point) -> int:
    """Return the orientation sign of finite binary coordinates, independent of EPS.

    Time Complexity:
        O(1) for fixed-width float inputs

    Examples:
        >>> orient(Point(0, 0), Point(2, 0), Point(0, 2))
        1
    """
    left = (b.x - a.x) * (c.y - a.y)
    right = (b.y - a.y) * (c.x - a.x)
    det = left - right
    if fabs(det) > 1e-15 * (fabs(left) + fabs(right)) and fabs(det) > 1e-300:
        return (det > 0) - (det < 0)
    if a.x == b.x == c.x or a.y == b.y == c.y:
        return 0
    # Cancellation or underflow. All binary denominators divide the largest.
    ratios = [x.as_integer_ratio() for x in (a.x, a.y, b.x, b.y, c.x, c.y)]
    scale = max(d for _, d in ratios)
    ax, ay, bx, by, cx, cy = (n * (scale // d) for n, d in ratios)
    exact = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return (exact > 0) - (exact < 0)


def _on_segment(a: Point, b: Point, p: Point) -> bool:
    if not (min(a.x, b.x) - EPS <= p.x <= max(a.x, b.x) + EPS
            and min(a.y, b.y) - EPS <= p.y <= max(a.y, b.y) + EPS):
        return False
    if a.x == b.x and a.y == b.y:
        return p == a
    if b < a:
        a, b = b, a
    return orient(a, b, p) == 0 or distance_sp(Segment(a, b), p) <= EPS


def ccw(a: Point, b: Point, c: Point) -> int:
    """Classify the position of ``c`` against directed segment ``a-b``.

    Args:
        a: Segment start.
        b: Segment end.
        c: Query point.

    Returns:
        ``COUNTER_CLOCKWISE``, ``CLOCKWISE``, ``ONLINE_BACK``,
        ``ONLINE_FRONT``, or ``ON_SEGMENT``.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> ccw(Point(0, 0), Point(2, 0), Point(3, 0)) == ONLINE_FRONT
        True
    """
    if _on_segment(a, b, c):
        return ON_SEGMENT
    turn = orient(a, b, c)
    if turn and fabs(cross(b - a, c - a)) > EPS * distance_pp(a, b):
        return turn
    return ONLINE_BACK if dot(b - a, c - a) < 0 else ONLINE_FRONT


def is_parallel(line1: LineLike, line2: LineLike) -> bool:
    """Return whether two lines are parallel.

    Args:
        line1: First line or segment.
        line2: Second line or segment.

    Returns:
        True if their direction vectors have cross product zero under EPS.
        A zero direction therefore returns True; this does not define a
        supporting line for coincident endpoints.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> is_parallel(axis, Line(Point(0, 2), Point(3, 2)))
        True
    """
    u, v = line1.direction(), line2.direction()
    return fabs(cross(u, v)) <= EPS * u.abs() * v.abs()


def is_orthogonal(line1: LineLike, line2: LineLike) -> bool:
    """Return whether two lines are orthogonal.

    Args:
        line1: First line or segment.
        line2: Second line or segment.

    Returns:
        True if their direction vectors have dot product zero under EPS.
        A zero direction therefore returns True; this does not define a
        supporting line for coincident endpoints.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> is_orthogonal(axis, Line(Point(1, 0), Point(1, 2)))
        True
    """
    u, v = line1.direction(), line2.direction()
    return fabs(dot(u, v)) <= EPS * u.abs() * v.abs()


def projection(line: LineLike, point: Point) -> Point:
    """Return the orthogonal projection of a point onto a line.

    Args:
        line: Target line or segment, treated as an infinite line.
        point: Point to project.

    Returns:
        Projected point on the line.

    Raises:
        ValueError: If ``line`` has zero length.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> projection(axis, Point(2, 3)) == Point(2, 0)
        True
    """
    base = line.direction()
    denom = norm2(base)
    if not denom or not isfinite(denom):
        unit = base.normalized()
        return line.start + unit.scale(dot(point - line.start, unit))
    return line.start + base.scale(dot(point - line.start, base) / denom)


def reflection(line: LineLike, point: Point) -> Point:
    """Return the reflection of a point across a line.

    Args:
        line: Mirror line or segment, treated as an infinite line.
        point: Point to reflect.

    Returns:
        Reflected point.

    Raises:
        ValueError: If the line endpoints coincide.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> reflection(axis, Point(2, 3)) == Point(2, -3)
        True
    """
    p = projection(line, point)
    return point + (p - point).scale(2.0)


def intersect(segment1: Segment, segment2: Segment) -> bool:
    """Return whether two segments intersect.

    Args:
        segment1: First segment.
        segment2: Second segment.

    Returns:
        True if the two segments have at least one common point under EPS.
        Endpoints are included, and zero-length segments are treated as points.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> intersect(base, Segment(Point(1, -1), Point(1, 1)))
        True
    """
    if segment1.start.x == segment1.end.x and segment1.start.y == segment1.end.y:
        return segment2.contains(segment1.start)
    if segment2.start.x == segment2.end.x and segment2.start.y == segment2.end.y:
        return segment1.contains(segment2.start)
    a, b, c, d = segment1.start, segment1.end, segment2.start, segment2.end
    if orient(a, b, c) * orient(a, b, d) < 0 and orient(c, d, a) * orient(c, d, b) < 0:
        return True
    return (segment1.contains(c) or segment1.contains(d)
            or segment2.contains(a) or segment2.contains(b))


def cross_point(line1: LineLike, line2: LineLike) -> Point:
    """Return the intersection point of two non-parallel lines.

    Args:
        line1: First line or segment.
        line2: Second line or segment.

    Returns:
        Intersection point of the supporting lines.

    Raises:
        ValueError: If the two supporting lines are parallel.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> vertical = Line(Point(2, 1), Point(2, 2))
        >>> cross_point(axis, vertical) == Point(2, 0)
        True
    """
    base1 = line1.direction()
    base2 = line2.direction()
    denom = cross(base1, base2)
    if fabs(denom) <= EPS * base1.abs() * base2.abs():
        raise ValueError('lines must not be parallel')
    ratio = cross(line2.start - line1.start, base2) / denom
    return line1.start + base1.scale(ratio)


def distance_pp(point1: Point, point2: Point) -> float:
    """Return the distance between two points.

    Args:
        point1: First point.
        point2: Second point.

    Returns:
        Euclidean distance.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> distance_pp(Point(0, 0), Point(3, 4))
        5.0
    """
    return (point1 - point2).abs()


def distance_lp(line: LineLike, point: Point) -> float:
    """Return the distance from a point to a line.

    Args:
        line: Target line or segment, treated as an infinite line.
        point: Query point.

    Returns:
        Euclidean distance to the supporting line.

    Raises:
        ValueError: If the line endpoints coincide.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> distance_lp(axis, Point(1, 3))
        3.0
    """
    u = line.direction()
    length = u.abs()
    if not length:
        raise ValueError('line endpoints must be distinct')
    return fabs(cross(u, point - line.start)) / length


def distance_sp(segment: Segment, point: Point) -> float:
    """Return the distance from a point to a segment.

    Args:
        segment: Target segment.
        point: Query point.

    Returns:
        Euclidean distance to the closed segment. Coincident endpoints are
        treated as a point. Projection is clamped to the segment using exact
        float comparisons rather than EPS, so tiny segments are not extended.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> distance_sp(base, Point(5, 4))
        5.0
    """
    direction = segment.direction()
    length_squared = direction.norm2()
    if not length_squared or not isfinite(length_squared):
        if not direction.abs():
            return distance_pp(segment.start, point)
        unit = direction.normalized()
        t = dot(unit, point - segment.start)
        if t <= 0:
            return distance_pp(segment.start, point)
        if t >= direction.abs():
            return distance_pp(segment.end, point)
        return fabs(cross(unit, point - segment.start))
    along = dot(direction, point - segment.start)
    if along <= 0.0:
        return distance_pp(segment.start, point)
    if along >= length_squared:
        return distance_pp(segment.end, point)
    return fabs(cross(direction, point - segment.start)) / direction.abs()


def distance_ss(segment1: Segment, segment2: Segment) -> float:
    """Return the distance between two segments.

    Args:
        segment1: First segment.
        segment2: Second segment.

    Returns:
        Euclidean distance between the segments, or zero if intersect reports
        an intersection under EPS. Zero-length segments are supported.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> distance_ss(base, Segment(Point(0, 2), Point(2, 2)))
        2.0
    """
    if intersect(segment1, segment2):
        return 0.0
    return min(
        distance_sp(segment1, segment2.start),
        distance_sp(segment1, segment2.end),
        distance_sp(segment2, segment1.start),
        distance_sp(segment2, segment1.end),
    )


def distance(obj1: Point | LineLike, obj2: Point | LineLike) -> float:
    """Return the Euclidean distance between supported geometry objects.

    Args:
        obj1: A point, line, or segment.
        obj2: A point, line, or segment.

    Returns:
        Euclidean distance for either argument order.

    Raises:
        ValueError: If a Line argument has coincident endpoints. Zero-length
            Segment arguments are supported as points.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> distance(Point(5, 4), base)
        5.0
    """
    if isinstance(obj1, Point) and isinstance(obj2, Point):
        return distance_pp(obj1, obj2)
    if isinstance(obj1, Segment) and isinstance(obj2, Segment):
        return distance_ss(obj1, obj2)
    if isinstance(obj1, Segment) and isinstance(obj2, Point):
        return distance_sp(obj1, obj2)
    if isinstance(obj1, Point) and isinstance(obj2, Segment):
        return distance_sp(obj2, obj1)
    if isinstance(obj1, Line) and isinstance(obj2, Point):
        return distance_lp(obj1, obj2)
    if isinstance(obj1, Point) and isinstance(obj2, Line):
        return distance_lp(obj2, obj1)
    if isinstance(obj1, Segment) and isinstance(obj2, Line):
        return distance_ls(obj2, obj1)
    if isinstance(obj1, Line) and isinstance(obj2, Segment):
        return distance_ls(obj1, obj2)
    if isinstance(obj1, Line) and isinstance(obj2, Line):
        return distance_ll(obj1, obj2)
    raise TypeError('unsupported geometry object combination')


def circle_relation(circle1: Circle, circle2: Circle) -> int:
    """Classify the positional relationship of two circles.

    Args:
        circle1: First circle.
        circle2: Second circle.

    Returns:
        4 if separate, 3 if externally tangent, 2 if crossing at two points,
        1 if internally tangent, and 0 if one contains the other. Concentric
        circles, including coincident circles, return 0. Other comparisons
        use EPS on distances. A point-circle contact returns 3 when external
        and internal tangency coincide.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency
        3
    """
    d = distance_pp(circle1.center, circle2.center)
    if d == 0.0:
        return 0
    r, big = sorted((circle1.radius, circle2.radius))
    return _circle_position(d, r, big)


def _circle_position(d: float, r: float, big: float) -> int:
    # Subtract nearby values first. Both d and big can dwarf the small radius.
    outer = (d - big) - r
    inner = d - (big - r) if d < big * 0.5 else (d - big) + r
    if outer > EPS:
        return 4
    if outer >= -min(EPS, EPS * r):
        return 3
    if inner < -EPS:
        return 0
    if inner <= min(EPS, EPS * min(r, d)):
        return 1
    return 2


def triangle_incircle(a: Point, b: Point, c: Point) -> Circle:
    """Return the incircle of a triangle.

    Args:
        a: First vertex.
        b: Second vertex.
        c: Third vertex.

    Returns:
        The incircle.

    Raises:
        ValueError: If the triangle has zero computed area.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> triangle_incircle(Point(0, 0), Point(4, 0), Point(0, 3)).radius
        1.0
    """
    ab = b - a
    ac = c - a
    twice_area = cross(ab, ac)
    if twice_area == 0.0:
        raise ValueError('triangle must be non-degenerate')
    la = distance_pp(b, c)
    lb = ac.abs()
    lc = ab.abs()
    perimeter = la + lb + lc
    center = a + (ab.scale(lb) + ac.scale(lc)).scale(1.0 / perimeter)
    radius = twice_area / perimeter
    if radius < 0.0:
        radius = -radius
    return Circle(center, radius)


def triangle_circumcircle(a: Point, b: Point, c: Point) -> Circle:
    """Return the circumcircle of a triangle.

    Args:
        a: First vertex.
        b: Second vertex.
        c: Third vertex.

    Returns:
        The circumcircle, computed from coordinate differences to reduce
        cancellation after a large translation.

    Raises:
        ValueError: If the triangle has zero computed area.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> triangle_circumcircle(Point(0, 0), Point(4, 0), Point(0, 3)).radius
        2.5
    """
    ab = b - a
    ac = c - a
    twice_area = cross(ab, ac)
    if twice_area == 0.0:
        raise ValueError('triangle must be non-degenerate')
    d = 2.0 * twice_area
    bb = ab.norm2()
    cc = ac.norm2()
    offset = Point(
        (bb * ac.y - cc * ab.y) / d,
        (cc * ab.x - bb * ac.x) / d,
    )
    return Circle(a + offset, offset.abs())


def intersect_circle_line(circle: Circle, line: LineLike) -> bool:
    """Return whether a circle and an infinite line intersect.

    Args:
        circle: Circle to test.
        line: Line to test.

    Returns:
        True if the circle circumference and the line have a common point.

    Raises:
        ValueError: If the line endpoints coincide.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> intersect_circle_line(circle, Line(Point(0, 1), Point(1, 1)))
        True
    """
    return sgn(distance_lp(line, circle.center) - circle.radius) <= 0


def intersect_circle_segment(circle: Circle, segment: Segment) -> bool:
    """Return whether a circle and a segment intersect.

    Args:
        circle: Circle to test.
        segment: Segment to test.

    Returns:
        True if the circle circumference and the segment have a common point
        under EPS. A segment wholly inside the disk returns False. Zero-length
        segments and zero-radius circles are supported.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> intersect_circle_segment(circle, Segment(Point(2, 0), Point(3, 0)))
        False
    """
    if sgn(distance_sp(segment, circle.center) - circle.radius) > 0:
        return False
    return (
        sgn(distance_pp(circle.center, segment.start) - circle.radius) >= 0
        or sgn(distance_pp(circle.center, segment.end) - circle.radius) >= 0
    )


def circle_line_cross_points(circle: Circle, line: LineLike) -> tuple[Point, Point]:
    """Return the intersection points of a circle and an infinite line.

    Args:
        circle: Circle to intersect.
        line: Line to intersect.

    Returns:
        Two intersection points sorted lexicographically. Tangency returns the
        same point twice. Gaps no larger than EPS are treated as tangency.

    Raises:
        ValueError: If the line endpoints coincide or the line misses the
            circle by more than EPS.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> sorted(p.x for p in circle_line_cross_points(circle, axis))
        [-1.0, 1.0]
    """
    foot = projection(line, circle.center)
    direction = line.direction()
    length = direction.abs()
    if length == 0.0:
        raise ValueError('line direction must be non-zero')
    distance = distance_lp(line, circle.center)
    if sgn(distance - circle.radius) > 0:
        raise ValueError('line does not intersect circle')
    if circle.radius - distance <= min(EPS, EPS * circle.radius):
        return foot, foot
    h2 = (circle.radius - distance) * (circle.radius + distance)
    h = sqrt(max(0.0, h2))
    unit = direction.scale(1.0 / length)
    p1 = foot - unit.scale(h)
    p2 = foot + unit.scale(h)
    return (p1, p2) if p1 < p2 else (p2, p1)


def circle_circle_cross_points(circle1: Circle, circle2: Circle) -> tuple[Point, Point]:
    """Return the intersection points of two circles.

    Args:
        circle1: First circle.
        circle2: Second circle.

    Returns:
        Two intersection points sorted lexicographically. Tangency returns the
        same point twice. Two coincident zero-radius circles return their
        center twice. Gaps no larger than EPS are treated as tangency.

    Raises:
        ValueError: If the circumferences do not meet under EPS, or coincident
            positive-radius circles have infinitely many intersection points.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> a, b = Circle(Point(0, 0), 5), Circle(Point(6, 0), 5)
        >>> sorted(round(p.y, 6) for p in circle_circle_cross_points(a, b))
        [-4.0, 4.0]
    """
    # Measure the chord from the smaller disk to retain its height when
    # the larger radius and the center distance are nearly equal.
    if circle1.radius > circle2.radius:
        circle1, circle2 = circle2, circle1
    vector = circle2.center - circle1.center
    d = vector.abs()
    r, big = circle1.radius, circle2.radius
    if d == 0.0:
        if big == 0.0:
            return circle1.center, circle1.center
        raise ValueError('concentric circles have no isolated intersections')
    gap = d - big
    relation = _circle_position(d, r, big)
    if relation in (0, 4):
        raise ValueError('circle circumferences do not intersect')
    unit = vector.normalized()
    if d < big * 0.5:
        a = 0.5 * (d + ((r - big) / d) * (r + big))
    else:
        a = 0.5 * (gap * (1.0 + big / d) + r * (r / d))
    if relation in (1, 3):
        a = r if relation == 3 else -r
    base = circle1.center + unit.scale(a)
    h = sqrt(max(0.0, (r - a) * (r + a)))
    normal = unit.rotate90().scale(h)
    p1, p2 = base - normal, base + normal
    return (p1, p2) if p1 < p2 else (p2, p1)


def tangent_points_from_point(circle: Circle, point: Point) -> list[Point]:
    """Return tangent points from an external point to a circle.

    Args:
        circle: Circle to touch.
        point: Query point.

    Returns:
        Two tangent points sorted lexicographically for an external point,
        one point for a boundary point under EPS, or [] for an interior point.
        A zero-radius circle returns its center once.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> len(tangent_points_from_point(circle, Point(2, 0)))
        2
    """
    vector = point - circle.center
    d = vector.abs()
    r = circle.radius
    if r == 0.0:
        return [circle.center]
    relation = sgn(d - r)
    if relation < 0:
        return []
    if relation == 0:
        return [point]
    unit = vector.scale(1.0 / d)
    cosine = r / d
    base = circle.center + unit.scale(r * cosine)
    h = r * sqrt(max(0.0, (1.0 - cosine) * (1.0 + cosine)))
    normal = Point(-unit.y, unit.x).scale(h)
    p1 = base - normal
    p2 = base + normal
    return [p1, p2] if p1 < p2 else [p2, p1]


def common_tangent_points(circle1: Circle, circle2: Circle) -> list[Point]:
    """Return tangent points on the first circle for common tangents.

    Args:
        circle1: First circle.
        circle2: Second circle.

    Returns:
        Points on ``circle1`` touched by common tangents, sorted
        lexicographically and deduplicated under EPS. Concentric circles with
        a positive radius return [] (coincident circles have no isolated
        tangent points to enumerate). Zero-radius circles are supported.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> len(common_tangent_points(circle, Circle(Point(3, 0), 1)))
        4
    """
    vector = circle2.center - circle1.center
    d = vector.abs()
    if d == 0.0:
        return [circle1.center] if circle1.radius == circle2.radius == 0.0 else []
    if circle1.radius == 0.0:
        return [circle1.center] if sgn(d - circle2.radius) >= 0 else []
    if circle2.radius == 0.0:
        return tangent_points_from_point(circle1, circle2.center)
    unit = vector.scale(1.0 / d)
    points: list[Point] = []
    for sign in (-1.0, 1.0):
        r = circle1.radius - sign * circle2.radius
        radius_gap = r if r >= 0.0 else -r
        relation = 1 if radius_gap == 0.0 else sgn(d - radius_gap)
        if relation < 0:
            continue
        cosine = (1.0 if r >= 0 else -1.0) if relation == 0 else r / d
        sine = sqrt(max(0.0, (1.0 - cosine) * (1.0 + cosine)))
        roots = [0.0] if relation == 0 else [-sine, sine]
        for h in roots:
            direction = Point(
                unit.x * cosine - unit.y * h,
                unit.y * cosine + unit.x * h,
            )
            points.append(circle1.center + direction.scale(circle1.radius))

    points.sort()
    unique: list[Point] = []
    for point in points:
        if not unique or point != unique[-1]:
            unique.append(point)
    return unique


def polygon_signed_area(points: list[Point]) -> float:
    """Return the signed area of a polygon.

    Args:
        points: Polygon vertices in cyclic order.

    Returns:
        Signed area, positive for counter-clockwise vertex order. Fewer than
        three vertices gives zero. Coordinates are translated to the first
        vertex before multiplication to reduce cancellation. The first vertex
        may also be repeated at the end.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_signed_area(triangle[::-1])
        -6.0
    """
    n = len(points)
    if n < 3:
        return 0.0
    x0, y0 = points[0].x, points[0].y
    area2 = 0.0
    for i in range(1, n - 1):
        area2 += (points[i].x - x0) * (points[i + 1].y - y0) - (points[i].y - y0) * (points[i + 1].x - x0)
    return area2 * 0.5


def polygon_area(points: list[Point]) -> float:
    """Return the area of a polygon.

    Args:
        points: Polygon vertices in cyclic order.

    Returns:
        Non-negative polygon area.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_area(triangle)
        6.0
    """
    area = polygon_signed_area(points)
    return area if area >= 0.0 else -area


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
    """Classify a point against a polygon.

    Args:
        points: Simple polygon vertices in cyclic order. Repeated consecutive
            vertices and a repeated closing vertex are allowed.
        point: Query point.

    Returns:
        ``POINT_INSIDE_POLYGON`` if inside, ``POINT_ON_POLYGON`` if on the
        boundary, and ``POINT_OUTSIDE_POLYGON`` otherwise. Empty input is
        outside. One vertex is treated as a point and two as a segment.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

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

    Supply strictly convex vertices in either cyclic order, without a closing
    duplicate. Empty, singleton and two-point hulls are also supported.

    Time Complexity:
        O(log n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> contains_point_in_convex_polygon(triangle, Point(2, 0)) == POINT_ON_POLYGON
        True
    """
    return locate_convex(points, point, orient, _on_segment)


def convex_hull(points: list[Point], keep_collinear: bool = False) -> list[int]:
    """Return CCW hull indices from the lexicographic minimum.

    Deduplicate exact coordinates by first occurrence. Collinear input yields
    the extremes, or all distinct points in sorted order with keep_collinear.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> points = [Point(0, 0), Point(1, 1), Point(4, 0), Point(0, 4)]
        >>> convex_hull(points)
        [0, 2, 3]
    """
    order = sorted(range(len(points)), key=points.__getitem__)
    return build_hull_indices(points, order, orient, keep_collinear,
                              lambda a, b: a.x == b.x and a.y == b.y)


def convex_polygon_diameter(points: list[Point]) -> tuple[int, int, float]:
    """Return one farthest pair on a convex polygon.

    Args:
        points: Convex polygon vertices in either cyclic orientation.
            Consecutive duplicate coordinates and a repeated closing vertex
            are allowed and ignored. Collinear inputs are supported.

    Returns:
        ``(i, j, squared_distance)`` for one farthest vertex pair, using
        indices into the original list. An all-equal input gives (0, 0, 0.0).
        Uses exact float comparisons rather than EPS for caliper rotation.

    Raises:
        ValueError: If the input is empty.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n) for the vertex/index lists.

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> i, j, distance2 = convex_polygon_diameter(triangle)
        >>> sorted((i, j)), distance2
        ([1, 2], 25.0)
    """
    if not points:
        raise ValueError('points must not be empty')
    index = [0]
    for k in range(1, len(points)):
        if points[k].x != points[index[-1]].x or points[k].y != points[index[-1]].y:
            index.append(k)
    if len(index) > 1 and points[index[-1]].x == points[0].x and points[index[-1]].y == points[0].y:
        index.pop()
    points = [points[k] for k in index]
    n = len(points)
    if n == 1:
        return 0, 0, 0.0
    if n == 2:
        return index[0], index[1], Point.squared_distance(points[0], points[1])
    if polygon_signed_area(points) < 0.0:
        points = list(reversed(points))
        index = list(reversed(index))

    i = min(range(n), key=lambda k: (points[k].y, points[k].x))
    j = max(range(n), key=lambda k: (points[k].y, points[k].x))
    def advance(a: int, b: int, c: int, d: int) -> bool:
        return (points[b] - points[a]) @ (points[d] - points[c]) >= 0.0

    pairs = caliper_pairs(n, i, j, advance)
    u, v = max(pairs, key=lambda pair: Point.squared_distance(points[pair[0]], points[pair[1]]))
    return index[u], index[v], Point.squared_distance(points[u], points[v])


def convex_cut(points: list[Point], line: LineLike) -> list[Point]:
    """Cut a convex polygon by a directed line.

    Args:
        points: Convex polygon vertices in cyclic order.
        line: Directed line. The returned polygon is the left side of this line.

    Returns:
        Vertices of the cut polygon in the input's cyclic orientation, or [].
        Boundary points are retained under EPS on distances. Original
        retained vertices are shared; intersections are new Point objects.

    Raises:
        ValueError: If the line endpoints coincide, even for an empty polygon.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> line = Line(Point(2, 1), Point(2, 0))  # Keep x >= 2.
        >>> polygon_area(convex_cut(triangle, line))
        1.5
    """
    n = len(points)
    direction = line.direction()
    if direction.x == 0.0 and direction.y == 0.0:
        raise ValueError('line endpoints must be distinct')
    if n == 0:
        return []
    direction = direction.normalized()
    result: list[Point] = []
    for i in range(n):
        cur = points[i]
        nxt = points[(i + 1) % n]
        cur_side = sgn(cross(direction, cur - line.start))
        nxt_side = sgn(cross(direction, nxt - line.start))
        if cur_side >= 0:
            result.append(cur)
        if cur_side * nxt_side < 0:
            d1 = cross(direction, cur - line.start)
            d2 = cross(direction, nxt - line.start)
            result.append(cur + (nxt - cur).scale(d1 / (d1 - d2)))
    # A segment is traversed twice when used as a degenerate polygon.
    vertices = [p for i, p in enumerate(result) if i == 0 or p != result[i - 1]]
    if len(vertices) > 1 and vertices[0] == vertices[-1]:
        vertices.pop()
    return vertices


def closest_pair_distance(points: list[Point]) -> float:
    """Return the minimum Euclidean distance among point pairs.

    Args:
        points: At least two finite-coordinate points; the list is not reordered.

    Returns:
        Minimum distance between two different input indices. Duplicate
        coordinates give zero. Uses hypot to avoid unnecessary overflow or
        underflow from squaring distances.

    Raises:
        ValueError: If fewer than two points are given.

    Time Complexity:
        O(n log n), using bottom-up divide and conquer.

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> closest_pair_distance(triangle)
        3.0
    """
    n = len(points)
    if n < 2:
        raise ValueError('at least two points are required')
    coords = sorted((point.x, point.y) for point in points)
    best = float('inf')
    for i in range(1, n):
        distance = hypot(coords[i][0] - coords[i - 1][0], coords[i][1] - coords[i - 1][1])
        if distance < best:
            best = distance
    if best == 0.0:
        return 0.0

    ordered = coords[:]
    buffer = coords[:]
    width = 1
    while width < n:
        for left in range(0, n, 2 * width):
            mid = min(left + width, n)
            right = min(mid + width, n)
            if mid == right:
                buffer[left:right] = ordered[left:right]
                continue
            i, j, k = left, mid, left
            while i < mid and j < right:
                if ordered[i][1] <= ordered[j][1]:
                    buffer[k] = ordered[i]
                    i += 1
                else:
                    buffer[k] = ordered[j]
                    j += 1
                k += 1
            while i < mid:
                buffer[k] = ordered[i]
                i += 1
                k += 1
            while j < right:
                buffer[k] = ordered[j]
                j += 1
                k += 1

            split_x = coords[mid][0]
            strip = [buffer[k] for k in range(left, right) if -best < buffer[k][0] - split_x < best]
            for i in range(len(strip)):
                x, y = strip[i]
                for j in range(i + 1, min(i + 8, len(strip))):
                    dx = strip[j][0] - x
                    dy = strip[j][1] - y
                    if dy >= best:
                        break
                    distance = hypot(dx, dy)
                    if distance < best:
                        best = distance
        ordered, buffer = buffer, ordered
        width *= 2
    return best


def minimum_enclosing_circle(points: list[Point]) -> Circle:
    """Return the minimum circle enclosing all points.

    Args:
        points: Non-empty list of finite-coordinate points. Duplicates are
            allowed. The input order is preserved.

    Returns:
        The minimum enclosing circle, up to floating-point rounding and EPS
        as a relative allowance capped at absolute EPS in containment tests.

    Raises:
        ValueError: If no point is given.

    Time Complexity:
        Expected O(n) over random shuffling; O(n**3) in the worst case.

    Space Complexity:
        O(n)

    Examples:
        >>> circle = minimum_enclosing_circle([Point(0, 0), Point(4, 0), Point(2, 1)])
        >>> circle.center == Point(2, 0) and circle.on_circle(Point(4, 0))
        True
    """

    def circle_from_two_points(a: Point, b: Point) -> Circle:
        center = Point((a.x + b.x) * 0.5, (a.y + b.y) * 0.5)
        return Circle(center, distance_pp(center, a))

    def circle_from_three_points(a: Point, b: Point, c: Point) -> Circle:
        try:
            return triangle_circumcircle(a, b, c)
        except ValueError:
            pairs = ((a, b), (b, c), (c, a))
            p, q = max(pairs, key=lambda pair: Point.squared_distance(pair[0], pair[1]))
            return circle_from_two_points(p, q)

    def circle_contains(circle: Circle, point: Point) -> bool:
        return distance_pp(circle.center, point) <= circle.radius + min(EPS, circle.radius * EPS)

    pts = points.copy()
    Random().shuffle(pts)
    circle = incremental_circle(pts, lambda p: Circle(p, 0.0), circle_from_two_points,
                                circle_from_three_points, circle_contains)
    # A rounded center may shift slightly after a large translation.
    circle.radius = max(distance_pp(circle.center, p) for p in pts)
    return circle


def circle_circle_intersection_area(circle1: Circle, circle2: Circle) -> float:
    """Return the area common to two circles.

    Args:
        circle1: First circle.
        circle2: Second circle.

    Returns:
        Non-negative disk intersection area. Zero-radius disks have area zero.
        Uses exact float comparisons for disjointness/containment rather than
        EPS, so small disks are not automatically assigned zero area.

    Time Complexity:
        O(1)

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> round(circle_circle_intersection_area(circle, Circle(Point(1, 0), 1)), 4)
        1.2284
    """
    r1 = circle1.radius
    r2 = circle2.radius
    if r1 == 0.0 or r2 == 0.0:
        return 0.0
    d = distance_pp(circle1.center, circle2.center)
    if d >= r1 + r2:
        return 0.0
    if d <= max(r1, r2) - min(r1, r2):
        r = min(r1, r2)
        return pi * r * r
    difference = (r1 - r2) * (r1 + r2)
    cos1 = (d * d + difference) / (2.0 * d * r1)
    cos2 = (d * d - difference) / (2.0 * d * r2)
    cos1 = max(-1.0, min(1.0, cos1))
    cos2 = max(-1.0, min(1.0, cos2))
    theta1 = 2.0 * acos(cos1)
    theta2 = 2.0 * acos(cos2)
    return 0.5 * r1 * r1 * (theta1 - sin(theta1)) + 0.5 * r2 * r2 * (theta2 - sin(theta2))


def circle_polygon_intersection_area(circle: Circle, polygon: list[Point]) -> float:
    """Return the area common to a circle and a simple polygon.

    Args:
        circle: Circle.
        polygon: Polygon vertices in cyclic order.

    Returns:
        Non-negative disk intersection area, independent of vertex orientation.
        Fewer than three vertices or a zero-radius circle gives zero.
        Uses exact float comparisons rather than EPS to preserve small areas.

    Time Complexity:
        O(n), where ``n = len(polygon)``.

    Space Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> round(circle_polygon_intersection_area(circle, triangle), 4)  # Quarter disk
        0.7854
    """

    def triangle_area(a: Point, b: Point, radius: float) -> float:
        direction = b - a
        acoef = norm2(direction)
        ts = [0.0, 1.0]
        if acoef != 0.0:
            signed_distance = cross(a, direction) / direction.abs()
            h2 = (radius - signed_distance) * (radius + signed_distance)
            if h2 > 0.0:
                midpoint = -dot(a, direction) / acoef
                half_chord = sqrt(h2 / acoef)
                t1 = midpoint - half_chord
                t2 = midpoint + half_chord
                if 0.0 < t1 < 1.0:
                    ts.append(t1)
                if 0.0 < t2 < 1.0:
                    ts.append(t2)
        ts.sort()
        area = 0.0
        for t1, t2 in zip(ts, ts[1:]):
            p = a + direction.scale(t1)
            q = a + direction.scale(t2)
            mid = a + direction.scale((t1 + t2) * 0.5)
            if mid.norm2() < radius * radius:
                area += cross(p, q) * 0.5
            else:
                # Outside the disk, use the signed area of the circular sector.
                area += 0.5 * radius * radius * atan2(cross(p, q), dot(p, q))
        return area

    n = len(polygon)
    if n < 3 or circle.radius == 0.0:
        return 0.0
    area = 0.0
    center = circle.center
    radius = circle.radius
    for i in range(n):
        a = polygon[i] - center
        b = polygon[(i + 1) % n] - center
        area += triangle_area(a, b, radius)
    return area if area >= 0.0 else -area


def koch_curve_points(start: Point, end: Point, depth: int) -> list[Point]:
    """Return points on a Koch curve segment.

    Args:
        start: Start point.
        end: End point.
        depth: Number of replacement iterations.

    Returns:
        Points along the curve from ``start`` to ``end``, including both
        endpoints.

    Raises:
        ValueError: If ``depth`` is negative.

    Time Complexity:
        O(4^depth)

    Space Complexity:
        O(4^depth)

    Examples:
        >>> len(koch_curve_points(Point(0, 0), Point(3, 0), depth=1))
        5
    """
    if depth < 0:
        raise ValueError('depth must be non-negative')
    points = [start, end]
    root3 = sqrt(3.0)
    for _ in range(depth):
        nxt = [points[0]]
        for a, b in zip(points, points[1:]):
            v = b - a
            s = a + v.scale(1.0 / 3.0)
            t = a + v.scale(2.0 / 3.0)
            w = t - s
            u = Point(s.x + (w.x - root3 * w.y) / 2.0, s.y + (root3 * w.x + w.y) / 2.0)
            nxt.extend((s, u, t, b))
        points = nxt
    return points


def argsort(points: list[Point]) -> list[Point]:
    """Sort stably by polar angle in (-pi, pi], giving the origin angle zero.

    Time Complexity:
        O(n log n)

    Examples:
        >>> a, b, c = Point(1, 0), Point(0, 1), Point(0, -1)
        >>> argsort([a, b, c]) == [c, a, b]
        True
    """
    return sorted(points, key=Point.arg)


def signed_angle(a: Point, b: Point) -> float:
    """Return the signed rotation in radians from a to b, both nonzero.

    Time Complexity:
        O(1)

    Examples:
        >>> round(signed_angle(Point(1, 0), Point(0, -1)), 4)
        -1.5708
    """
    if not a.abs() or not b.abs():
        raise ValueError('expected nonzero vectors')
    return atan2(cross(a, b), dot(a, b))


def angle(a: Point, b: Point) -> float:
    """Return the smaller angle between two nonzero vectors in radians.

    Time Complexity:
        O(1)

    Examples:
        >>> round(angle(Point(1, 0), Point(0, -1)), 4)
        1.5708
    """
    return fabs(signed_angle(a, b))


def segment_intersection(first: Segment, second: Segment) -> Point | Segment | None:
    """Return a single point, a closed overlap, or None, including endpoint contact.

    Time Complexity:
        O(1)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> vertical = Segment(Point(1, -1), Point(1, 1))
        >>> segment_intersection(base, vertical) == Point(1, 0)
        True
    """
    a, b, c, d = first.start, first.end, second.start, second.end
    if orient(a, b, c) * orient(a, b, d) < 0 and orient(c, d, a) * orient(c, d, b) < 0:
        u, v = b - a, d - c
        det = cross(u, v)
        if fabs(det) > 1e-14 * u.abs() * v.abs():
            return a + u.scale(cross(c - a, v) / det)
        # An exact sign can establish a crossing even when det rounded to zero.
        ax, ay, bx, by, cx, cy, dx, dy = map(Fraction, (a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y))
        ux, uy, vx, vy = bx - ax, by - ay, dx - cx, dy - cy
        t = ((cx - ax) * vy - (cy - ay) * vx) / (ux * vy - uy * vx)
        return Point(float(ax + t * ux), float(ay + t * uy))
    common = [p for p in (a, b) if second.contains(p)]
    common.extend(p for p in (c, d) if first.contains(p))
    if common:
        lo, hi = min(common), max(common)
        return lo if lo == hi else Segment(lo, hi)
    return None


def distance_ll(first: Line, second: Line) -> float:
    """Return the distance between two nondegenerate infinite lines.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> distance_ll(axis, Line(Point(0, 2), Point(1, 2)))
        2.0
    """
    if not first.direction().abs() or not second.direction().abs():
        raise ValueError('line endpoints must be distinct')
    return distance_lp(first, second.start) if is_parallel(first, second) else 0.0


def distance_ls(line: Line, segment: Segment) -> float:
    """Return the distance between an infinite line and a closed segment.

    Time Complexity:
        O(1)

    Examples:
        >>> axis = Line(Point(0, 0), Point(1, 0))
        >>> distance_ls(axis, Segment(Point(1, 2), Point(3, 4)))
        2.0
    """
    u = line.direction().normalized()
    a = cross(u, segment.start - line.start)
    b = cross(u, segment.end - line.start)
    return 0.0 if (a < 0) != (b < 0) else min(fabs(a), fabs(b))


def circle_segment_cross_points(circle: Circle, segment: Segment) -> list[Point]:
    """Return zero, one or two circumference intersections in lexical order.

    Time Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> circle_segment_cross_points(circle, base)
        [Point(1.0, 0.0)]
    """
    if not segment.direction().abs():
        return [segment.start] if circle.on_circle(segment.start) else []
    if not intersect_circle_line(circle, segment):
        return []
    a, b = circle_line_cross_points(circle, segment)
    result = [a] if segment.contains(a) else []
    if a != b and segment.contains(b):
        result.append(b)
    return result


def polygon_perimeter(points: list[Point]) -> float:
    """Return the length of the closed walk along the polygon.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_perimeter(triangle)
        12.0
    """
    return sum((distance_pp(points[i - 1], p) for i, p in enumerate(points)), 0.0)


def polygon_centroid(points: list[Point]) -> Point:
    """Return the area centroid of a simple polygon of nonzero area.

    Time Complexity:
        O(n)

    Examples:
        >>> points = [Point(0, 0), Point(3, 0), Point(0, 6)]
        >>> polygon_centroid(points) == Point(1, 2)
        True
    """
    if len(points) < 3:
        raise ValueError('zero area')
    origin = points[0]
    area2 = 0.0
    moment = Point(0, 0)
    for i in range(2, len(points)):
        a, b = points[i - 1] - origin, points[i] - origin
        w = cross(a, b)
        area2 += w
        moment += (a + b).scale(w)
    if not area2:
        raise ValueError('zero area')
    return origin + moment.scale(1 / (3 * area2))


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

    The result follows the first polygon's orientation. Empty and degenerate
    operands are valid. Use exact binary coordinates and round only the result.

    Time Complexity:
        O(n + m) rational operations

    Space Complexity:
        O(n + m)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> inner = [Point(0, 0), Point(1, 0), Point(0, 2)]
        >>> polygon_area(convex_polygon_intersection(triangle, inner))
        1.0
    """
    if not first or not second:
        return []
    result = rational_polygon_intersection(
        [_exact_point(p) for p in first], [_exact_point(p) for p in second]
    )
    return [Point(float(p.x), float(p.y)) for p in result]


def half_plane_intersection(lines: list[Line]) -> list[Point] | None:
    """Intersect closed left half-planes, returning floating vertices in CCW order.

    An empty intersection gives [], a point or segment gives one or two
    vertices, and any unbounded intersection gives None. Computation uses
    the exact binary inputs and rounds only the result.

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
    exact: list[RationalLine] = []
    for line in lines:
        exact.append(RationalLine(_exact_point(line.start), _exact_point(line.end)))
    result = rational_half_planes(exact)
    return None if result is None else [Point(float(p.x), float(p.y)) for p in result]


def convex_polygon_distance(first: list[Point], second: list[Point]) -> float:
    """Return the minimum distance between two closed convex polygons.

    Supply vertices in cyclic order. Points and segments are valid. Empty
    operands raise ValueError. Intersections and containment give zero.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> other = [Point(6, 0), Point(8, 0), Point(6, 2)]
        >>> convex_polygon_distance(triangle, other)
        2.0
    """
    diff = minkowski_sum(first, [-p for p in second])
    if not diff:
        raise ValueError("expected two nonempty polygons")
    origin = Point(0, 0)
    # A metric query must preserve positive distances smaller than EPS.
    if len(diff) >= 3 and all(orient(diff[i - 1], p, origin) >= 0 for i, p in enumerate(diff)):
        return 0.0
    return min(distance_sp(Segment(diff[i - 1], p), origin) for i, p in enumerate(diff))


def _exact_point(p: Point) -> RationalPoint:
    return RationalPoint(Rational.from_finite(p.x), Rational.from_finite(p.y))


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
        4.0
    """

    @staticmethod
    def _edge_direction_turn(p: Point, q: Point, a: Point, b: Point) -> int:
        # Near parallelism, subtracting first can round a true crossing to zero.
        left = (q.x - p.x) * (b.y - a.y)
        right = (q.y - p.y) * (b.x - a.x)
        det = left - right
        if fabs(det) > 1e-15 * (fabs(left) + fabs(right)) and fabs(det) > 1e-300:
            return (det > 0) - (det < 0)
        exact = (Fraction(q.x) - Fraction(p.x)) * (Fraction(b.y) - Fraction(a.y)) - (
            Fraction(q.y) - Fraction(p.y)
        ) * (Fraction(b.x) - Fraction(a.x))
        return (exact > 0) - (exact < 0)

    __slots__ = ('_original',)

    def __init__(self, points: list[Point]):
        super().__init__(points, orient, Point(0, 0))
        self._original = points.copy()

    def max_dot_index(self, direction: Point) -> int:
        """Return one index maximizing the dot product with direction."""
        return self._support(direction.rotate90())

    def max_dot(self, direction: Point) -> float:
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
        contacts = self._line_contacts(a, b, lambda p, q: self._edge_direction_turn(p, q, a, b))
        if not contacts:
            return []
        axis = RationalLine(_exact_point(a), _exact_point(b))
        hits = [
            (
                _exact_point(p)
                if p is q
                else rational_cross_point(axis, RationalLine(_exact_point(p), _exact_point(q)))
            )
            for p, q in contacts
        ]
        return [Point(float(r.x), float(r.y)) for r in sorted(hits, reverse=b < a)]


def convex_polygon_width(points: list[Point]) -> float:
    """Return the minimum width of a nonempty convex polygon in cyclic order.

    Points and segments have width zero.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> round(convex_polygon_width(triangle), 6)
        2.4
    """
    poly = canonical_polygon(points, orient)
    if not poly:
        raise ValueError("empty polygon")
    if len(poly) < 3:
        return 0.0
    return min(height / d.abs() for _, d, _, _, height in box_supports(poly, Point.dot, Point.cross))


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


def circle_union_area(circles: list[Circle]) -> float:
    """Return the union area of closed disks, ignoring duplicates and point disks.

    Sweep covered angles and integrate the exposed arcs counterclockwise.
    Each connected component uses its own origin to limit cancellation.
    Overlap and containment use the represented distances without EPS.

    Time Complexity:
        O(n^2 log n)

    Space Complexity:
        O(n)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> round(circle_union_area([circle, Circle(Point(1, 0), 1)]), 4)
        5.0548
    """
    disks: list[Circle] = []
    for disk in sorted(circles, key=lambda c: -c.radius):
        if disk.radius and not any(
            distance_pp(disk.center, c.center) <= c.radius - disk.radius for c in disks
        ):
            disks.append(disk)

    components = DisjointSetUnion(len(disks))
    for i, disk in enumerate(disks):
        for j in range(i):
            other = disks[j]
            if distance_pp(disk.center, other.center) < disk.radius + other.radius:
                components.merge(i, j)

    contributions: list[float] = []
    tau = 2.0 * pi
    for group in components.groups():
        origin = disks[group[0]].center
        for i in group:
            center, r = disks[i].center, disks[i].radius
            covered: list[tuple[float, float]] = []
            for j in group:
                if i == j:
                    continue
                offset = disks[j].center - center
                d, s = offset.abs(), disks[j].radius
                if d >= r + s:
                    continue
                # Half-angle formula in the triangle of sides d, r, s.
                # acos loses precision when a tiny disk covers a short arc.
                numerator = fsum((s, r, -d)) * fsum((s, d, -r))
                denominator = (d + r + s) * fsum((d, r, -s))
                half = 2 * atan2(sqrt(numerator), sqrt(denominator))
                start = (atan2(offset.y, offset.x) - half) % tau
                end = start + 2 * half
                if end > tau:
                    covered.append((0.0, end - tau))
                    end = tau
                covered.append((start, end))

            if not covered:
                contributions.append(pi * r * r)
                continue
            covered.sort()
            covered.append((tau, tau))
            local = center - origin
            angle = 0.0
            arcs: list[float] = []
            for start, end in covered:
                if angle < start:
                    # Green's theorem on the gap [angle, start].
                    mid, half = (angle + start) * 0.5, (start - angle) * 0.5
                    arcs.append(r * (r * half + sin(half) * (local.x * cos(mid) + local.y * sin(mid))))
                angle = max(angle, end)
            contributions.append(fsum(arcs))
    return fsum(contributions)


__all__ = [
    'AffineTransform',
    'CLOCKWISE',
    'COUNTER_CLOCKWISE',
    'Circle',
    'ConvexPolygon',
    'EPS',
    'Line',
    'LineLike',
    'ONLINE_BACK',
    'ONLINE_FRONT',
    'ON_SEGMENT',
    'POINT_INSIDE_POLYGON',
    'POINT_ON_POLYGON',
    'POINT_OUTSIDE_POLYGON',
    'Point',
    'Segment',
    'abs',
    'angle',
    'argsort',
    'ccw',
    'circle_circle_cross_points',
    'circle_circle_intersection_area',
    'circle_line_cross_points',
    'circle_polygon_intersection_area',
    'circle_relation',
    'circle_segment_cross_points',
    'circle_union_area',
    'closest_pair_distance',
    'common_tangent_points',
    'contains_point_in_convex_polygon',
    'contains_point_in_polygon',
    'convex_cut',
    'convex_hull',
    'convex_polygon_diameter',
    'convex_polygon_distance',
    'convex_polygon_intersection',
    'convex_polygon_width',
    'cross',
    'cross_point',
    'distance',
    'distance_ll',
    'distance_lp',
    'distance_ls',
    'distance_pp',
    'distance_sp',
    'distance_ss',
    'dot',
    'equals',
    'get_eps',
    'half_plane_intersection',
    'intersect',
    'intersect_circle_line',
    'intersect_circle_segment',
    'is_convex_polygon',
    'is_orthogonal',
    'is_parallel',
    'koch_curve_points',
    'minimum_bounding_rectangle',
    'minimum_enclosing_circle',
    'minkowski_sum',
    'norm2',
    'orient',
    'polygon_area',
    'polygon_centroid',
    'polygon_perimeter',
    'polygon_signed_area',
    'projection',
    'reflection',
    'segment_intersection',
    'set_eps',
    'sgn',
    'signed_angle',
    'tangent_points_from_point',
    'triangle_circumcircle',
    'triangle_incircle',
]
