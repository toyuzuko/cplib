#!/usr/bin/env python3

from __future__ import annotations

import random
from bisect import bisect_left, bisect_right
from collections.abc import Iterator, Sequence
from math import gcd, hypot, isqrt
from typing import NamedTuple

from cplib.algorithm.sort import merge_sort
from cplib.mathematics.rational import Rational
from cplib.geometry.rational import (
    AffineTransform as RationalTransform,
    Line as RationalLine,
    Point as RationalPoint,
    cross_point as rational_cross_point,
    half_plane_intersection as rational_half_planes,
)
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
from cplib.datastructure.dsu import DisjointSetUnion
from cplib.datastructure.fenwicktree import FenwickTree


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
    2D point with integer coordinates.

    Do not mutate coordinates while a point is used as a dictionary key or
    set element. Complexity bounds count arithmetic operations and do not
    include the cost of arbitrary-precision integer arithmetic.

    Attributes:
        x (int): X-coordinate of the point.
        y (int): Y-coordinate of the point.

    Space Complexity:
        O(1)

    Examples:
        >>> p, q = Point(3, 4), Point(1, 2)
        >>> p + q, p * q, p @ q  # Sum, dot product and cross product
        (Point(4, 6), 11, 2)
    """
    __slots__ = ('x', 'y')

    def __init__(self, x: int, y: int):
        """Initialize a point with given coordinates.

        Args:
            x: X-coordinate.
            y: Y-coordinate.

        Returns:
            None.

        Time Complexity:
            O(1)

        Examples:
            >>> p = Point(3, 4)
            >>> (p.x, p.y)
            (3, 4)
        """
        self.x = x
        self.y = y

    def scale(self, k: int) -> Point:
        """Return the vector multiplied by k."""
        return Point(self.x * k, self.y * k)

    def norm2(self) -> int:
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
        """Add two points (vector addition).

        Args:
            other: The point to add.

        Returns:
            A new Point representing the sum of the two points.
        """
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: 'Point') -> 'Point':
        """Subtract two points (vector subtraction).

        Args:
            other: The point to subtract.

        Returns:
            A new Point representing the difference of the two points.
        """
        return Point(self.x - other.x, self.y - other.y)

    def __neg__(self) -> 'Point':
        """Negate a point (reverse direction).

        Returns:
            A new Point with negated coordinates.
        """
        return Point(-self.x, -self.y)

    def __eq__(self, other: object) -> bool:
        """Check if two points are equal.

        Args:
            other: The object to compare with.

        Returns:
            True if other is a Point with equal x and y coordinates, False otherwise.
        """
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __mul__(self, other: 'Point') -> int:
        """Compute dot product of two points.

        Args:
            other: The point to compute dot product with.

        Returns:
            The dot product (scalar value).
        """
        return self.x * other.x + self.y * other.y

    def __matmul__(self, other: 'Point') -> int:
        """Compute cross product of two points.

        The cross product in 2D gives the signed area of the parallelogram
        formed by the two vectors.

        Args:
            other: The point to compute cross product with.

        Returns:
            The cross product (scalar value). Positive if other is counter-clockwise
            from self, negative if clockwise, zero if collinear.
        """
        return self.x * other.y - self.y * other.x

    def __lt__(self, other: 'Point') -> bool:
        if self.x != other.x:
            return self.x < other.x
        return self.y < other.y

    def sgn(self) -> int:
        """
        Get the sign/quadrant of the point for angular sorting.

        Used for sorting points by angle. Points are classified into three groups:
        -1: Below x-axis (y < 0)
         0: On positive x-axis (y = 0, x >= 0)
         1: Above x-axis or on negative x-axis (y > 0 or (y = 0, x < 0))

        Returns:
            -1, 0, or 1 based on the point's position relative to x-axis.

        Time Complexity:
            O(1)

        Examples:
            >>> Point(2, 0).sgn()
            0
        """
        if self.y < 0: return -1
        if self.y == 0 and self.x >= 0: return 0
        return 1

    def __hash__(self) -> int:
        u = self.x * 2 if self.x >= 0 else -self.x * 2 - 1
        v = self.y * 2 if self.y >= 0 else -self.y * 2 - 1
        s = u + v
        return (s * (s + 1) // 2) + v

    @staticmethod
    def dot(p1: 'Point', p2: 'Point') -> int:
        """
        Compute dot product of two points (static method).

        Args:
            p1: First point.
            p2: Second point.

        Returns:
            The dot product of p1 and p2.

        Time Complexity:
            O(1)

        Examples:
            >>> Point.dot(Point(1, 2), Point(3, 4))
            11
        """
        return p1.x * p2.x + p1.y * p2.y

    @staticmethod
    def cross(p1: 'Point', p2: 'Point') -> int:
        """
        Compute cross product of two points (static method).

        Args:
            p1: First point.
            p2: Second point.

        Returns:
            The cross product of p1 and p2.

        Time Complexity:
            O(1)

        Examples:
            >>> Point.cross(Point(1, 0), Point(0, 1))
            1
        """
        return p1.x * p2.y - p1.y * p2.x

    @staticmethod
    def squared_distance(p1: 'Point', p2: 'Point') -> int:
        """
        Calculate squared distance between two points.

        Args:
            p1: First point.
            p2: Second point.

        Returns:
            Squared distance between the points.

        Time Complexity:
            O(1)

        Examples:
            >>> Point.squared_distance(Point(0, 0), Point(3, 4))
            25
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
        >>> ordered = argsort([Point(0, 1), Point(1, 0), Point(-1, 0)])
        >>> [(p.x, p.y) for p in ordered]
        [(1, 0), (0, 1), (-1, 0)]
    """
    items = [(p.sgn(), p) for p in points]

    def cmp_func(item1: tuple[int, Point], item2: tuple[int, Point]) -> bool:
        s1, p1 = item1
        s2, p2 = item2
        if s1 != s2:
            return s1 < s2
        return Point.cross(p1, p2) > 0

    return [p for _, p in merge_sort(items, cmp_func)]


def point_pairs_within_distance(points: Sequence[Point], radius: int) -> Iterator[tuple[int, int]]:
    """Enumerate index pairs at Euclidean distance at most radius.

    Args:
        points: Integer points, possibly with repeated coordinates.
        radius: Nonnegative integer distance limit.

    Yields:
        Each pair ``(i, j)`` with ``i < j`` once, in unspecified order.
        Radius zero matches exactly the pairs at coincident coordinates.

    Raises:
        ValueError: If radius is negative.

    Time Complexity:
        Expected O(n + p) for p reported pairs.

    Space Complexity:
        O(n)

    Examples:
        >>> points = [Point(0, 0), Point(3, 4), Point(0, 0)]
        >>> sorted(point_pairs_within_distance(points, 5))
        [(0, 1), (0, 2), (1, 2)]
        >>> list(point_pairs_within_distance(points, 0))
        [(0, 2)]
    """
    if radius < 0:
        raise ValueError('radius must be non-negative')
    side = max(radius, 1)
    limit = radius * radius
    buckets: dict[tuple[int, int], list[int]] = {}
    # Any matching pair lies in equal or neighboring cells. Each quarter of
    # a cell is a clique, so dense cells pay for their scans in reported pairs.
    for j, point in enumerate(points):
        x, y = point.x, point.y
        a, b = x // side, y // side
        for u in range(a - 1, a + 2):
            for v in range(b - 1, b + 2):
                for i in buckets.get((u, v), ()):
                    dx, dy = points[i].x - x, points[i].y - y
                    if dx * dx + dy * dy <= limit:
                        yield i, j
        buckets.setdefault((a, b), []).append(j)


def closest_points(points: list[Point]) -> tuple[int, int]:
    """
    Find the pair of points with minimum Euclidean distance.

    Implements an efficient divide-and-conquer algorithm to find the closest
    pair of points in a 2D plane. The algorithm builds a segment tree-like
    structure bottom-up, maintaining y-sorted arrays for each segment and
    computing closest pairs iteratively from pairs of child intervals.

    Args:
        points: List of Point objects representing points in 2D space.
                Must contain at least 2 points.

    Returns:
        Tuple of two indices (i, j) representing the closest pair of points,
        where points[i] and points[j] have the minimum distance among all pairs.

    Raises:
        ValueError: If fewer than 2 points are provided.

    Time Complexity:
        O(n log n), where n is the number of points

    Space Complexity:
        O(n)

    Examples:
        >>> pts = [Point(0, 0), Point(5, 5), Point(1, 1)]
        >>> closest_points(pts)
        (0, 2)
    """
    n = len(points)
    if n < 2: raise ValueError("at least two points required")

    order_x = merge_sort(list(range(n)), cmp = lambda i, j: points[i].x < points[j].x)

    xs = [points[i].x for i in order_x]
    ys = [points[i].y for i in order_x]
    inf = (max(xs) - min(xs))**2 + (max(ys) - min(ys))**2 + 1
    log  = (n - 1).bit_length()
    size = 1 << log
    node_y:  list[list[int]] = [[] for _ in range(2 * size)]
    node_d:  list[int] = [inf] * (2 * size)
    node_pr: list[tuple[int, int]] = [(-1, -1)] * (2 * size)

    for v in range(size, size + n):
        idx = v - size
        node_y[v] = [idx]

    best_d = inf
    best_pair = (-1, -1)

    for v in range(size - 1, 0, -1):
        lc, rc = v * 2, v * 2 + 1
        if not node_y[lc]:
            node_y[v], node_d[v], node_pr[v] = node_y[rc], node_d[rc], node_pr[rc]
            continue
        if not node_y[rc]:
            node_y[v], node_d[v], node_pr[v] = node_y[lc], node_d[lc], node_pr[lc]
            continue
        dl, dr = node_d[lc], node_d[rc]
        d, pair = (dl, node_pr[lc]) if dl < dr else (dr, node_pr[rc])

        merged: list[int] = []
        ly, ry = node_y[lc], node_y[rc]
        i = j = 0
        while i < len(ly) and j < len(ry): # merge sort
            if ys[ly[i]] <= ys[ry[j]]:
                merged.append(ly[i])
                i += 1
            else:
                merged.append(ry[j])
                j += 1
        merged.extend(ly[i:])
        merged.extend(ry[j:])
        # A child has only one consumer. Retain just the active merge frontier.
        node_y[lc] = []
        node_y[rc] = []

        if d == inf:
            i0, i1 = ly[0], ry[0]
            dx = xs[i0] - xs[i1]
            dy = ys[i0] - ys[i1]
            d = dx * dx + dy * dy
            pair = (order_x[i0], order_x[i1])

        depth   = v.bit_length() - 1
        seg_len = 1 << (log - depth)
        start   = (v << (log - depth)) - size
        mid_x = xs[start + (seg_len >> 1)]
        strip = [idx for idx in merged if (xs[idx] - mid_x) ** 2 < d]

        for s in range(len(strip)):
            y0, x0, i0 = ys[strip[s]], xs[strip[s]], order_x[strip[s]]
            for t in range(s + 1, min(s + 8, len(strip))):
                dy = ys[strip[t]] - y0
                if dy * dy >= d:
                    break
                dx = xs[strip[t]] - x0
                dsq = dx * dx + dy * dy
                if dsq < d:
                    d = dsq
                    pair = (i0, order_x[strip[t]])

        node_y[v], node_d[v], node_pr[v] = merged, d, pair
        if d < best_d:
            best_d, best_pair = d, pair

    return best_pair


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


def convex_layers(points: list[Point]) -> list[int]:
    """
    Compute onion-decomposition layers of distinct integer points.

    Repeatedly remove every point on the boundary of the convex hull of the
    remaining points. The returned layer numbers are 1-indexed.

    Args:
        points: Distinct points.

    Returns:
        ``layers[i]`` is the iteration in which ``points[i]`` is removed.

    Raises:
        ValueError: If duplicate points are given.

    Time Complexity:
        ``O(n log^2 n)``

    Space Complexity:
        ``O(n)``

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> convex_layers(triangle + [Point(1, 1)])
        [1, 1, 1, 2]
    """

    class DecrementalLeftHull:
        def __init__(self, coords: list[tuple[int, int]]) -> None:
            self.xs = [x for x, _ in coords]
            self.ys = [y for _, y in coords]
            self.n = len(coords)
            size = max(1, 2 * self.n)
            self.bl = [0] * size
            self.br = [0] * size
            self.left = [0] * size
            self.right = [0] * size
            self.lch = [-1] * size
            self.rch = [-1] * size
            self.root = 0 if self.n else -1
            if self.n:
                self._build(0, 0, self.n)

        def _cross(self, a: int, b: int, c: int) -> int:
            return (self.xs[b] - self.xs[a]) * (self.ys[c] - self.ys[a]) - (self.ys[b] - self.ys[a]) * (self.xs[c] - self.xs[a])

        def _is_leaf(self, node: int) -> bool:
            return self.lch[node] == -1 and self.rch[node] == -1

        def _pull(self, node: int) -> None:
            lnode = self.lch[node]
            rnode = self.rch[node]
            split_y = self.ys[self.left[rnode]]
            while not self._is_leaf(lnode) or not self._is_leaf(rnode):
                a = self.bl[lnode]
                b = self.br[lnode]
                c = self.bl[rnode]
                d = self.br[rnode]
                if a != b and self._cross(a, b, c) > 0:
                    lnode = self.lch[lnode]
                elif c != d and self._cross(b, c, d) > 0:
                    rnode = self.rch[rnode]
                elif a == b:
                    rnode = self.lch[rnode]
                elif c == d:
                    lnode = self.rch[lnode]
                else:
                    s1 = self._cross(a, b, c)
                    s2 = self._cross(b, a, d)
                    if s1 + s2 == 0 or s1 * self.ys[d] + s2 * self.ys[c] < split_y * (s1 + s2):
                        lnode = self.rch[lnode]
                    else:
                        rnode = self.lch[rnode]
            self.bl[node] = self.left[lnode]
            self.br[node] = self.left[rnode]

        def _build(self, node: int, left: int, right: int) -> None:
            self.left[node] = left
            self.right[node] = right
            if right - left == 1:
                self.lch[node] = -1
                self.rch[node] = -1
                self.bl[node] = left
                self.br[node] = left
                return
            mid = (left + right) >> 1
            self.lch[node] = node + 1
            self.rch[node] = node + 2 * (mid - left)
            self._build(self.lch[node], left, mid)
            self._build(self.rch[node], mid, right)
            self._pull(node)

        def _erase(self, node: int, left: int, right: int) -> int:
            if node == -1 or right <= self.left[node] or self.right[node] <= left:
                return node
            if left <= self.left[node] and self.right[node] <= right:
                return -1
            self.lch[node] = self._erase(self.lch[node], left, right)
            self.rch[node] = self._erase(self.rch[node], left, right)
            if self.lch[node] == -1:
                return self.rch[node]
            if self.rch[node] == -1:
                return self.lch[node]
            self._pull(node)
            return node

        def _collect_hull(self, node: int, left: int, right: int, res: list[int]) -> None:
            if self._is_leaf(node):
                res.append(self.left[node])
                return
            if right <= self.bl[node]:
                self._collect_hull(self.lch[node], left, right, res)
            elif self.br[node] <= left:
                self._collect_hull(self.rch[node], left, right, res)
            else:
                self._collect_hull(self.lch[node], left, self.bl[node], res)
                self._collect_hull(self.rch[node], self.br[node], right, res)

        def get_hull(self) -> list[int]:
            if self.root == -1:
                return []
            res: list[int] = []
            self._collect_hull(self.root, 0, self.n - 1, res)
            return res

        def erase(self, index: int) -> None:
            self.root = self._erase(self.root, index, index + 1)

    n = len(points)
    if n == 0:
        return []
    sorted_points = sorted((p.y, p.x, i) for i, p in enumerate(points))
    for i in range(1, n):
        if sorted_points[i][:2] == sorted_points[i - 1][:2]:
            raise ValueError('points must be distinct')

    coords = [(x, y) for y, x, _ in sorted_points]
    original_index = [idx for _, _, idx in sorted_points]
    left = DecrementalLeftHull(coords)
    right_coords = [(-x, -y) for x, y in reversed(coords)]
    right = DecrementalLeftHull(right_coords)
    layers_in_sorted_order = [0] * n
    answer = [0] * n

    removed_count = 0
    layer = 1
    while removed_count < n:
        hull = set(left.get_hull())
        for idx in right.get_hull():
            hull.add(n - 1 - idx)
        for idx in hull:
            layers_in_sorted_order[idx] = layer
            removed_count += 1
            left.erase(idx)
            right.erase(n - 1 - idx)
        layer += 1

    for sorted_idx, layer in enumerate(layers_in_sorted_order):
        answer[original_index[sorted_idx]] = layer
    return answer


def furthest_points(points: list[Point]) -> tuple[int, int]:
    """
    Find the pair of points with maximum Euclidean distance.

    Implements the rotating calipers algorithm on the convex hull to find
    the diameter (furthest pair) of a point set. The algorithm exploits the
    property that the furthest pair must lie on the convex hull.

    Args:
        points: List of Point objects representing points in 2D space.
                Must contain at least 2 points.

    Returns:
        Tuple of two indices (i, j) representing the furthest pair of points,
        where points[i] and points[j] have the maximum distance among all pairs.

    Raises:
        ValueError: If fewer than 2 points are provided.

    Examples:
        >>> points = [Point(0, 0), Point(3, 0), Point(0, 4)]
        >>> i, j = furthest_points(points)
        >>> sorted((i, j))
        [1, 2]
        >>> Point.squared_distance(points[i], points[j])
        25

    Time Complexity:
        O(n log n), where n is the number of points

    Space Complexity:
        O(n)
    """
    n = len(points)
    if n < 2: raise ValueError("at least two points required")

    hull = convex_hull(points)
    m = len(hull)
    if m < 2: return 0, 1
    i, j, _ = convex_polygon_diameter([points[k] for k in hull])
    return hull[i], hull[j]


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
                             Circle.from_diameter, Circle.from_three_points, Circle.contains)


class AffineTransform(AffineMap[int]):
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
    _scalar = staticmethod(int)

    def __call__(self, p: Coordinates[int]) -> Point:
        """Transform a point, including the translation."""
        return Point(self.a * p.x + self.b * p.y + self.tx, self.c * p.x + self.d * p.y + self.ty)

    def apply_vector(self, v: Coordinates[int]) -> Point:
        """Transform a displacement, omitting the translation."""
        return Point(self.a * v.x + self.b * v.y, self.c * v.x + self.d * v.y)

    def inverse(self) -> RationalTransform:
        """Return the exact rational inverse. Singular maps raise ValueError."""
        return RationalTransform(self.a, self.b, self.c, self.d, self.tx, self.ty).inverse()


class Line:
    """Directed infinite line through two distinct points.

    Space Complexity:
        O(1)

    Examples:
        >>> Line(Point(0, 0), Point(2, 0)).direction()
        Point(2, 0)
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
    """
    Line segment defined by two endpoints.

    Attributes:
        start (Point): Starting point of the segment.
        end (Point): Ending point of the segment.

    Space Complexity:
        O(1)

    Examples:
        >>> s1 = Segment(Point(0, 0), Point(2, 2))
        >>> s2 = Segment(Point(0, 2), Point(2, 0))
        >>> s1.intersects(s2)  # True, they intersect at (1, 1)
        True
    """
    __slots__ = ('start', 'end')

    def direction(self) -> Point:
        """Return end minus start."""
        return self.end - self.start

    def __init__(self, start: Point, end: Point):
        """Initialize a segment with two endpoints.

        Args:
            start: Starting point of the segment.
            end: Ending point of the segment.

        Returns:
            None.

        Time Complexity:
            O(1)

        Examples:
            >>> s = Segment(Point(0, 0), Point(1, 1))
            >>> ((s.start.x, s.start.y), (s.end.x, s.end.y))
            ((0, 0), (1, 1))
        """
        self.start = start
        self.end = end

    def __eq__(self, other: object) -> bool:
        """Check if two segments are equal.

        Two segments are equal if they have the same endpoints (in any order).

        Args:
            other: The object to compare with.

        Returns:
            True if other is a Segment with the same endpoints, False otherwise.
        """
        if not isinstance(other, Segment):
            return NotImplemented
        return (self.start == other.start and self.end == other.end) or (self.start == other.end and self.end == other.start)

    def length(self) -> float:
        """
        Calculate the Euclidean length of the segment.

        Returns:
            The length of the segment as a float.

        Time Complexity:
            O(1)

        Examples:
            >>> Segment(Point(0, 0), Point(3, 4)).length()
            5.0
        """
        return hypot(self.end.x - self.start.x, self.end.y - self.start.y)

    def contains(self, point: Point) -> bool:
        """
        Check if a point lies on the segment.

        Args:
            point: The point to check.

        Returns:
            True if the point lies on the segment, False otherwise.

        Time Complexity:
            O(1)

        Examples:
            >>> Segment(Point(0, 0), Point(2, 2)).contains(Point(1, 1))
            True
        """
        return _on_segment(self.start, self.end, point)

    def intersects(self, other: 'Segment') -> bool:
        """
        Check if two segments intersect.

        Args:
            other: The segment to check intersection with.

        Returns:
            True if the segments intersect (including endpoint touching), False otherwise.

        Time Complexity:
            O(1)

        Examples:
            >>> s1 = Segment(Point(0, 0), Point(2, 2))
            >>> s2 = Segment(Point(0, 2), Point(2, 0))
            >>> s1.intersects(s2)
            True
        """
        a, b, c, d = self.start, self.end, other.start, other.end
        if max(min(a.x, b.x), min(c.x, d.x)) > min(max(a.x, b.x), max(c.x, d.x)):
            return False
        if max(min(a.y, b.y), min(c.y, d.y)) > min(max(a.y, b.y), max(c.y, d.y)):
            return False
        return orient(a, b, c) * orient(a, b, d) <= 0 and orient(c, d, a) * orient(c, d, b) <= 0


def count_manhattan_intersections(segments: list[Segment]) -> int:
    """Count intersections between horizontal and vertical line segments.

    Args:
        segments: Axis-aligned line segments. A zero-length segment is
            classified as horizontal.

    Returns:
        Number of intersecting horizontal-vertical pairs, including endpoint
        touching. Multiple pairs at the same coordinate are counted separately.
        Pairs of two horizontal or two vertical segments are not counted.

    Raises:
        ValueError: If a segment is neither horizontal nor vertical.

    Time Complexity:
        O(n log n), where n is the number of segments.

    Space Complexity:
        O(n)

    Examples:
        >>> base = Segment(Point(0, 0), Point(2, 0))
        >>> vertical = Segment(Point(1, -1), Point(1, 1))
        >>> count_manhattan_intersections([base, vertical])
        1
    """
    horizontal: list[tuple[int, int, int]] = []
    vertical: list[tuple[int, int, int]] = []
    for segment in segments:
        x1 = segment.start.x
        y1 = segment.start.y
        x2 = segment.end.x
        y2 = segment.end.y
        if y1 == y2:
            if x1 > x2:
                x1, x2 = x2, x1
            horizontal.append((x1, x2, y1))
        elif x1 == x2:
            if y1 > y2:
                y1, y2 = y2, y1
            vertical.append((x1, y1, y2))
        else:
            raise ValueError('all segments must be axis-aligned')

    if not horizontal or not vertical:
        return 0

    ys = sorted({y for _, _, y in horizontal})
    bit = FenwickTree(len(ys))
    events: list[tuple[int, int, int, int]] = []
    for x1, x2, y in horizontal:
        yi = bisect_left(ys, y)
        events.append((x1, 0, yi, yi))
        events.append((x2, 2, yi, yi))
    for x, y1, y2 in vertical:
        events.append((x, 1, y1, y2))

    answer = 0
    for _, kind, y1, y2 in sorted(events):
        if kind == 0:
            bit.add(y1, 1)
        elif kind == 2:
            bit.add(y1, -1)
        else:
            left = bisect_left(ys, y1)
            right = bisect_right(ys, y2)
            answer += bit.range_sum(left, right)
    return answer


class Circle:
    """
    Circle represented exactly with scaled integer center coordinates.

    The actual center is
    ``(center_num.x / denominator, center_num.y / denominator)`` and the
    squared radius is ``radius_squared_num / denominator^2``. Integer-centered
    circles constructed by ``Circle(center, radius)`` keep the same public
    ``center`` and ``radius`` access as before.

    Attributes:
        center_num: Scaled numerator of the center coordinates.
        denominator: Positive center denominator.
        radius_squared_num: Numerator of the squared radius under the same
            denominator scale.

    Space Complexity:
        O(1)

    Examples:
        >>> c1 = Circle(Point(0, 0), 5)
        >>> c2 = Circle.from_diameter(Point(0, 0), Point(2, 0))
        >>> c1.contains(Point(3, 4))  # True
        True
        >>> c1.intersects(c2)  # True
        True
    """

    __slots__ = ('center_num', 'denominator', 'radius_squared_num')

    def __init__(self, center: Point, radius: int):
        """Initialize a circle with center and radius.

        Args:
            center: Center point of the circle.
            radius: Radius of the circle (non-negative integer).

        Returns:
            None.

        Time Complexity:
            O(1)

        Examples:
            >>> c = Circle(Point(0, 0), 5)
            >>> ((c.center.x, c.center.y), c.radius)
            ((0, 0), 5)
        """
        if radius < 0:
            raise ValueError('radius must be non-negative')
        self.center_num = Point(center.x, center.y)
        self.denominator = 1
        self.radius_squared_num = radius * radius

    @classmethod
    def _from_scaled(cls, center_x_num: int, center_y_num: int, denominator: int, radius_squared_num: int) -> 'Circle':
        assert denominator > 0  # positive scale denominator
        assert radius_squared_num >= 0  # squared radius numerator
        g = gcd(gcd(abs(center_x_num), abs(center_y_num)), denominator)
        if g > 1:
            center_x_num //= g
            center_y_num //= g
            denominator //= g
            radius_squared_num //= g * g
        circle = cls.__new__(cls)
        circle.center_num = Point(center_x_num, center_y_num)
        circle.denominator = denominator
        circle.radius_squared_num = radius_squared_num
        return circle

    @classmethod
    def from_diameter(cls, p1: Point, p2: Point) -> 'Circle':
        """
        Construct the circle whose diameter endpoints are ``p1`` and ``p2``.

        Args:
            p1: First diameter endpoint.
            p2: Second diameter endpoint.

        Returns:
            The exact circle with segment ``p1-p2`` as a diameter.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)

        Examples:
            >>> c = Circle.from_diameter(Point(0, 0), Point(1, 1))
            >>> (c.center_num.x, c.center_num.y, c.denominator)
            (1, 1, 2)
        """
        cx_num = p1.x + p2.x
        cy_num = p1.y + p2.y
        denominator = 2
        dx = p1.x * denominator - cx_num
        dy = p1.y * denominator - cy_num
        radius_squared_num = dx * dx + dy * dy
        return cls._from_scaled(cx_num, cy_num, denominator, radius_squared_num)

    @classmethod
    def from_three_points(cls, p1: Point, p2: Point, p3: Point) -> 'Circle':
        """
        Construct the circumcircle of three points.

        If the points are collinear, returns the circle using the farthest pair
        as its diameter.

        Args:
            p1: First point.
            p2: Second point.
            p3: Third point.

        Returns:
            The exact circumcircle, or the farthest-pair diameter circle for
            collinear input.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)

        Examples:
            >>> c = Circle.from_three_points(Point(0, 0), Point(2, 0), Point(0, 2))
            >>> (c.center.x, c.center.y, c.radius_squared_num)
            (1, 1, 2)
        """
        x1, y1 = p1.x, p1.y
        x2, y2 = p2.x, p2.y
        x3, y3 = p3.x, p3.y

        det = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
        if det == 0:
            pairs = [(p1, p2), (p1, p3), (p2, p3)]
            far_p1, far_p2 = max(pairs, key=lambda pr: Point.squared_distance(pr[0], pr[1]))
            return cls.from_diameter(far_p1, far_p2)

        c1 = x1 * x1 + y1 * y1
        c2 = x2 * x2 + y2 * y2
        c3 = x3 * x3 + y3 * y3
        cx_num = c1 * (y2 - y3) + c2 * (y3 - y1) + c3 * (y1 - y2)
        cy_num = c1 * (x3 - x2) + c2 * (x1 - x3) + c3 * (x2 - x1)

        denominator = det if det > 0 else -det
        if det < 0:
            cx_num, cy_num = -cx_num, -cy_num

        dx = x1 * denominator - cx_num
        dy = y1 * denominator - cy_num
        radius_squared_num = dx * dx + dy * dy
        return cls._from_scaled(cx_num, cy_num, denominator, radius_squared_num)

    @property
    def center(self) -> Point:
        """
        Return the center when it has integer coordinates.

        Returns:
            Center point.

        Raises:
            ValueError: If the center has non-integer coordinates.

        Time Complexity:
            O(1)

        Examples:
            >>> c = Circle(Point(0, 0), 3)
            >>> (c.center.x, c.center.y)
            (0, 0)
        """
        if self.denominator != 1:
            raise ValueError('center has non-integer coordinates')
        return Point(self.center_num.x, self.center_num.y)

    @property
    def radius(self) -> int:
        """
        Return the radius when it is an integer.

        Returns:
            Integer radius.

        Raises:
            ValueError: If the center or radius is non-integer.

        Time Complexity:
            O(1)

        Examples:
            >>> Circle(Point(0, 0), 3).radius
            3
        """
        if self.denominator != 1:
            raise ValueError('center has non-integer coordinates')
        radius = isqrt(self.radius_squared_num)
        if radius * radius != self.radius_squared_num:
            raise ValueError('radius is non-integer')
        return radius

    def __eq__(self, other: object) -> bool:
        """Check if two circles are equal.

        Args:
            other: The object to compare with.

        Returns:
            True if other is a Circle with the same center and radius, False otherwise.
        """
        if not isinstance(other, Circle):
            return NotImplemented
        return (
            self.center_num == other.center_num
            and self.denominator == other.denominator
            and self.radius_squared_num == other.radius_squared_num
        )

    def contains(self, point: Point) -> bool:
        """
        Check if a point is inside or on the circle.

        Args:
            point: The point to check.

        Returns:
            True if the point is inside or on the circle boundary, False otherwise.

        Time Complexity:
            O(1)

        Examples:
            >>> Circle(Point(0, 0), 5).contains(Point(3, 4))
            True
        """
        dx = point.x * self.denominator - self.center_num.x
        dy = point.y * self.denominator - self.center_num.y
        return dx * dx + dy * dy <= self.radius_squared_num

    def on_circle(self, point: Point) -> bool:
        """
        Check if a point is exactly on the circle boundary.

        Args:
            point: The point to check.

        Returns:
            True if the point is on the circle boundary, False otherwise.

        Time Complexity:
            O(1)

        Examples:
            >>> Circle.from_diameter(Point(0, 0), Point(2, 0)).on_circle(Point(0, 0))
            True
        """
        dx = point.x * self.denominator - self.center_num.x
        dy = point.y * self.denominator - self.center_num.y
        return dx * dx + dy * dy == self.radius_squared_num

    def intersects(self, other: 'Circle') -> bool:
        """
        Check whether the two closed disks overlap.

        Args:
            other: The circle to check intersection with.

        Returns:
            True if the disks share a point, including tangency or one disk
            contained in the other. This does not require their boundaries
            to intersect. Rational centers and non-integer radii created by
            from_diameter or from_three_points are handled exactly.

        Time Complexity:
            O(1)

        Examples:
            >>> Circle(Point(0, 0), 5).intersects(Circle(Point(8, 0), 3))
            True
        """
        d1, d2 = self.denominator, other.denominator
        dx = self.center_num.x * d2 - other.center_num.x * d1
        dy = self.center_num.y * d2 - other.center_num.y * d1
        a = self.radius_squared_num * d2 * d2
        b = other.radius_squared_num * d1 * d1
        gap = dx * dx + dy * dy - a - b
        return gap <= 0 or gap * gap <= 4 * a * b


def manhattan_mst(points: list[Point]) -> tuple[list[tuple[int, int]], int]:
    """
    Compute a minimum spanning tree under Manhattan distance.

    Args:
        points: Integer-coordinate points. Duplicates are allowed, and the
            input list and coordinates are not modified.

    Returns:
        A pair ``(edges, total_weight)``. ``edges`` contains ``n - 1`` pairs of
        point indices (zero pairs for empty input). Empty and singleton
        inputs have total weight zero.

    Time Complexity:
        O(n log n), where n is the number of points

    Space Complexity:
        O(n)

    Examples:
        >>> manhattan_mst([Point(0, 0), Point(1, 0), Point(0, 1)])[1]
        2
    """
    n = len(points)
    if n <= 1:
        return [], 0

    coords = [(p.x, p.y) for p in points]
    empty = (-max(abs(x) + abs(y) for x, y in coords) - 1, -1)
    work = coords[:]
    edges: list[tuple[int, int, int]] = []
    ids = list(range(n))

    for ph in range(4):
        ids.sort(key=lambda i: (work[i][0] + work[i][1], work[i][1]), reverse=True)
        xs = sorted(set(x for x, _ in work))
        fenwick: list[tuple[int, int]] = [empty] * len(xs)

        for idx in ids:
            x, y = work[idx]
            xi = bisect_left(xs, x)
            best = empty
            k = xi + 1
            while k > 0:
                if best[0] <= fenwick[k - 1][0]:
                    best = fenwick[k - 1]
                k -= k & -k
            if best[1] != -1:
                j = best[1]
                w = abs(coords[idx][0] - coords[j][0]) + abs(coords[idx][1] - coords[j][1])
                edges.append((w, idx, j))

            value = x - y
            k = xi + 1
            while k <= len(xs):
                if fenwick[k - 1][0] <= value:
                    fenwick[k - 1] = (value, idx)
                k += k & -k

        work = [(y, x) for x, y in work]
        if ph == 1:
            work = [(x, -y) for x, y in work]

    edges.sort()
    dsu = DisjointSetUnion(n)
    result: list[tuple[int, int]] = []
    total = 0
    for w, u, v in edges:
        if dsu.merge(u, v):
            result.append((u, v))
            total += w
            if len(result) == n - 1:
                break
    return result, total


def euclidean_mst(points: list[Point]) -> list[tuple[int, int]]:
    """
    Compute a minimum spanning tree under Euclidean distance.

    The implementation builds the Delaunay triangulation and then applies
    Kruskal's algorithm to its edges. Edge comparisons use squared distance, so
    no floating-point arithmetic is used.

    Args:
        points: Integer-coordinate points. Duplicates are allowed, and the
            input list and coordinates are not modified.

    Returns:
        ``n - 1`` pairs of point indices, sorted lexicographically, each with
        ``u < v``. Empty and singleton inputs return []. Duplicate points
        are connected using zero-length edges.

    Time Complexity:
        O(n log n), where n is the number of points; the construction is
        deterministic. This counts integer arithmetic operations.

    Space Complexity:
        O(n)

    Examples:
        >>> euclidean_mst([Point(0, 0), Point(1, 0), Point(0, 1)])
        [(0, 1), (0, 2)]
    """
    n = len(points)
    if n <= 1:
        return []

    candidate_edges = delaunay_edges(points)

    def weight(edge: tuple[int, int]) -> int:
        return Point.squared_distance(points[edge[0]], points[edge[1]])

    candidate_edges.sort(key=weight)
    dsu = DisjointSetUnion(n)
    result: list[tuple[int, int]] = []
    for u, v in candidate_edges:
        if dsu.merge(u, v):
            if u > v:
                u, v = v, u
            result.append((u, v))
            if len(result) == n - 1:
                break
    result.sort()
    return result


def delaunay_edges(points: list[Point]) -> list[tuple[int, int]]:
    """
    Return edges of a Delaunay triangulation, plus duplicate-point links.

    Duplicate points are connected to their representative point so that graph
    algorithms such as Euclidean MST can still span all original indices.
    For cocircular points one triangulation is selected; the result does not
    include every edge that could belong to a Delaunay triangulation.
    Collinear distinct points are connected consecutively along their line.

    Args:
        points: Integer-coordinate points in the plane. The input list and
            coordinates are not modified.

    Returns:
        Undirected edge pairs ``(u, v)`` between original point indices, with
        no self-loops or repeated undirected pairs. Edge orientation and
        output order are unspecified. Empty and singleton inputs return [].
        Each duplicate connects to the first input index at that coordinate.

    Time Complexity:
        O(n log n), where n is the number of points; the divide-and-conquer
        construction is deterministic. This counts integer arithmetic
        operations, whose bit cost depends on coordinate magnitudes.

    Space Complexity:
        O(n)

    Examples:
        >>> sorted(tuple(sorted(edge)) for edge in delaunay_edges([Point(0, 0), Point(1, 0), Point(0, 1)]))
        [(0, 1), (0, 2), (1, 2)]
    """
    return _DelaunayTriangulation(points).get_edges()


class _DelaunayTriangulation:
    __slots__ = ('pos_x', 'pos_y', 'edge_to', 'edge_ccw', 'edge_cw', 'edge_rev', 'edge_enabled', 'open_address', 'mappings')

    def __init__(self, points: list[Point]) -> None:
        self.pos_x = [p.x for p in points]
        self.pos_y = [p.y for p in points]
        self.edge_to: list[int] = []
        self.edge_ccw: list[int] = []
        self.edge_cw: list[int] = []
        self.edge_rev: list[int] = []
        self.edge_enabled: list[bool] = []
        self.open_address: list[int] = []
        self.mappings = list(range(len(points)))
        self._solve()

    def _get_open_address(self) -> int:
        if self.open_address:
            return self.open_address.pop()
        self.edge_to.append(-1)
        self.edge_ccw.append(-1)
        self.edge_cw.append(-1)
        self.edge_rev.append(-1)
        self.edge_enabled.append(False)
        return len(self.edge_to) - 1

    def _new_edge(self, u: int, v: int) -> tuple[int, int]:
        euv = self._get_open_address()
        evu = self._get_open_address()
        self.edge_ccw[euv] = self.edge_cw[euv] = euv
        self.edge_ccw[evu] = self.edge_cw[evu] = evu
        self.edge_to[euv] = v
        self.edge_to[evu] = u
        self.edge_rev[euv] = evu
        self.edge_rev[evu] = euv
        self.edge_enabled[euv] = True
        self.edge_enabled[evu] = True
        return euv, evu

    def _erase_single_edge(self, e: int) -> None:
        eccw = self.edge_ccw[e]
        ecw = self.edge_cw[e]
        self.edge_cw[eccw] = ecw
        self.edge_ccw[ecw] = eccw
        self.edge_enabled[e] = False

    def _erase_edge_bidirectional(self, e: int) -> None:
        rev = self.edge_rev[e]
        self._erase_single_edge(e)
        self._erase_single_edge(rev)
        self.open_address.append(e)
        self.open_address.append(rev)

    def _insert_ccw_after(self, e: int, x: int) -> None:
        xccw = self.edge_ccw[x]
        self.edge_ccw[e] = xccw
        self.edge_cw[xccw] = e
        self.edge_cw[e] = x
        self.edge_ccw[x] = e

    def _insert_cw_after(self, e: int, x: int) -> None:
        xcw = self.edge_cw[x]
        self.edge_cw[e] = xcw
        self.edge_ccw[xcw] = e
        self.edge_ccw[e] = x
        self.edge_cw[x] = e

    def _is_ccw(self, a: int, b: int, c: int) -> int:
        abx = self.pos_x[b] - self.pos_x[a]
        aby = self.pos_y[b] - self.pos_y[a]
        acx = self.pos_x[c] - self.pos_x[a]
        acy = self.pos_y[c] - self.pos_y[a]
        cross = abx * acy - aby * acx
        return (cross > 0) - (cross < 0)

    def _in_circle(self, a: int, b: int, c: int, d: int) -> bool:
        ax = self.pos_x[a] - self.pos_x[d]
        ay = self.pos_y[a] - self.pos_y[d]
        bx = self.pos_x[b] - self.pos_x[d]
        by = self.pos_y[b] - self.pos_y[d]
        cx = self.pos_x[c] - self.pos_x[d]
        cy = self.pos_y[c] - self.pos_y[d]
        bxc = bx * cy - by * cx
        cxa = cx * ay - cy * ax
        axb = ax * by - ay * bx
        an = ax * ax + ay * ay
        bn = bx * bx + by * by
        cn = cx * cx + cy * cy
        return bxc * an + cxa * bn + axb * cn > 0

    def _go_next(self, ea: int) -> tuple[int, int]:
        ap = self.edge_to[ea]
        eap = self.edge_ccw[self.edge_rev[ea]]
        return ap, eap

    def _go_prev(self, ea: int) -> tuple[int, int]:
        ap = self.edge_to[self.edge_cw[ea]]
        eap = self.edge_rev[self.edge_cw[ea]]
        return ap, eap

    def _go_bottom(self, a: int, ea: int, b: int, eb: int) -> tuple[int, int, int, int]:
        while True:
            ap, eap = self._go_prev(ea)
            if self._is_ccw(b, a, ap) > 0:
                a, ea = ap, eap
                continue
            bp, ebp = self._go_next(eb)
            if self._is_ccw(a, b, bp) < 0:
                b, eb = bp, ebp
                continue
            break
        return a, ea, b, eb

    def _get_maximum(self, a: int, ea: int, to_min: bool) -> tuple[int, int]:
        ans = (a, ea)
        p, ep = a, ea
        while True:
            p, ep = self._go_next(ep)
            if to_min:
                ans = min(ans, (p, ep))
            else:
                ans = max(ans, (p, ep))
            if ep == ea:
                break
        return ans

    def _dfs(self, a: int, ea: int, b: int, eb: int) -> tuple[int, int]:
        a, ea = self._get_maximum(a, ea, False)
        b, eb = self._get_maximum(b, eb, True)
        al, eal, bl, ebl = self._go_bottom(a, ea, b, eb)
        bu, ebu, au, eau = self._go_bottom(b, eb, a, ea)
        ebl = self.edge_cw[ebl]
        ebu = self.edge_cw[ebu]

        abl, bal = self._new_edge(al, bl)
        self._insert_cw_after(abl, eal)
        self._insert_ccw_after(bal, ebl)
        if al == au:
            eau = abl
        if bl == bu:
            ebu = bal

        ap, eap = al, eal
        bp, ebp = bl, ebl
        while ap != au or bp != bu:
            a2 = self.edge_to[eap]
            b2 = self.edge_to[ebp]
            nxeap = self.edge_ccw[eap]
            nxebp = self.edge_cw[ebp]

            if eap != eau and nxeap != abl:
                a1 = self.edge_to[nxeap]
                if self._in_circle(ap, bp, a2, a1):
                    self._erase_edge_bidirectional(eap)
                    eap = nxeap
                    continue

            if ebp != ebu and nxebp != bal:
                b1 = self.edge_to[nxebp]
                if self._in_circle(b2, ap, bp, b1):
                    self._erase_edge_bidirectional(ebp)
                    ebp = nxebp
                    continue

            choose_a = ebp == ebu
            if eap != eau and ebp != ebu:
                if self._is_ccw(ap, bp, b2) < 0:
                    choose_a = True
                elif self._is_ccw(a2, ap, bp) < 0:
                    choose_a = False
                else:
                    choose_a = self._in_circle(ap, bp, b2, a2)

            if choose_a:
                nxeap = self.edge_ccw[self.edge_rev[eap]]
                hab, hba = self._new_edge(a2, bp)
                self._insert_cw_after(hab, nxeap)
                self._insert_ccw_after(hba, ebp)
                eap = nxeap
                ap = a2
            else:
                nxebp = self.edge_cw[self.edge_rev[ebp]]
                hba, hab = self._new_edge(b2, ap)
                self._insert_ccw_after(hba, nxebp)
                self._insert_cw_after(hab, eap)
                ebp = nxebp
                bp = b2

        return al, abl

    def _solve_range(self, l: int, r: int) -> tuple[int, int]:
        if r - l == 2:
            uv, _ = self._new_edge(l, l + 1)
            return l, uv
        if r - l == 3:
            u = l
            v = l + 1
            w = l + 2
            uv, vu = self._new_edge(u, v)
            vw, wv = self._new_edge(v, w)
            ccw = self._is_ccw(u, v, w)
            if ccw == 0:
                self._insert_ccw_after(vu, vw)
            if ccw > 0:
                uw, wu = self._new_edge(u, w)
                self._insert_cw_after(uv, uw)
                self._insert_cw_after(vw, vu)
                self._insert_cw_after(wu, wv)
                return u, uv
            if ccw < 0:
                uw, wu = self._new_edge(u, w)
                self._insert_ccw_after(uv, uw)
                self._insert_ccw_after(vw, vu)
                self._insert_ccw_after(wu, wv)
                return v, vu
            return u, uv

        m = (l + r) >> 1
        a, ea = self._solve_range(l, m)
        b, eb = self._solve_range(m, r)
        return self._dfs(a, ea, b, eb)

    def _solve(self) -> None:
        n = len(self.pos_x)
        if n <= 1:
            return

        order = sorted(range(n), key=lambda i: (self.pos_x[i], self.pos_y[i]))
        original_x = self.pos_x
        original_y = self.pos_y
        unique_x: list[int] = []
        unique_y: list[int] = []
        representative: list[int] = []
        mappings = [0] * n

        prev_x: int | None = None
        prev_y: int | None = None
        for i in order:
            x = original_x[i]
            y = original_y[i]
            if prev_x is None or x != prev_x or y != prev_y:
                unique_x.append(x)
                unique_y.append(y)
                representative.append(i)
                mappings[i] = i
                prev_x = x
                prev_y = y
            else:
                mappings[i] = representative[-1]

        self.pos_x = unique_x
        self.pos_y = unique_y
        if len(unique_x) >= 2:
            self._solve_range(0, len(unique_x))

        for e in range(len(self.edge_to)):
            self.edge_to[e] = representative[self.edge_to[e]]
        self.pos_x = original_x
        self.pos_y = original_y
        self.mappings = mappings

    def get_edges(self) -> list[tuple[int, int]]:
        """
        Collect active undirected edges and duplicate-point links.

        Returns:
            A new list of pairs of original point indices.

        Time Complexity:
            O(m + n), where m is the number of stored directed edge slots and n is the number of input points
        """
        res: list[tuple[int, int]] = []
        for e in range(len(self.edge_to)):
            if self.edge_enabled[e]:
                rev = self.edge_rev[e]
                if e < rev:
                    continue
                res.append((self.edge_to[e], self.edge_to[rev]))
        for v, rep in enumerate(self.mappings):
            if v != rep:
                res.append((v, rep))
        return res


def _det(a: Point, b: Point, c: Point) -> int:
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def orient(a: Point, b: Point, c: Point) -> int:
    """Return +1 for left, -1 for right, 0 for collinear.

    Time Complexity:
        O(1)

    Examples:
        >>> orient(Point(0, 0), Point(2, 0), Point(0, 2))
        1
    """
    det = _det(a, b, c)
    return (det > 0) - (det < 0)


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


def polygon_signed_area2(points: list[Point]) -> int:
    """Return twice the signed area, positive for CCW order.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_signed_area2(triangle[::-1])
        -12
    """
    return sum(points[i - 1] @ p for i, p in enumerate(points))


def polygon_area2(points: list[Point]) -> int:
    """Return twice the absolute area of a simple polygon.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_area2(triangle)
        12
    """
    return abs(polygon_signed_area2(points))


def primitive_direction(vector: Point) -> Point:
    """Reduce a nonzero vector by its coordinate gcd, preserving its sign.

    Time Complexity:
        O(log C) for coordinate bound C

    Examples:
        >>> primitive_direction(Point(6, -4))
        Point(3, -2)
    """
    g = gcd(vector.x, vector.y)
    if not g:
        raise ValueError('expected a nonzero vector')
    return Point(vector.x // g, vector.y // g)


def line_coefficients(line: Line | Segment) -> tuple[int, int, int]:
    """Return primitive coefficients (a,b,c) for ax+by+c=0 with the first nonzero positive.

    Time Complexity:
        O(log C) for coordinate bound C

    Examples:
        >>> line_coefficients(Line(Point(0, 2), Point(3, 2)))
        (0, 1, -2)
    """
    normal = primitive_direction(line.direction()).rotate90()
    if normal.x < 0 or normal.x == 0 and normal.y < 0:
        normal = -normal
    return normal.x, normal.y, -(normal * line.start)


def lattice_points_on_segment(segment: Segment) -> int:
    """Count lattice points including both endpoints, counting a singleton once.

    Time Complexity:
        O(log C) for coordinate bound C

    Examples:
        >>> lattice_points_on_segment(Segment(Point(0, 0), Point(4, 2)))
        3
    """
    d = segment.direction()
    return gcd(d.x, d.y) + 1


def polygon_boundary_lattice_points(points: list[Point]) -> int:
    """Count lattice points on the boundary of a simple lattice polygon.

    Time Complexity:
        O(n log C) for coordinate bound C

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_boundary_lattice_points(triangle)
        8
    """
    return sum(gcd(p.x - points[i - 1].x, p.y - points[i - 1].y) for i, p in enumerate(points))


def polygon_interior_lattice_points(points: list[Point]) -> int:
    """Use Pick's theorem for a simple lattice polygon of positive area without holes.

    Time Complexity:
        O(n log C) for coordinate bound C

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> polygon_interior_lattice_points(triangle)
        3
    """
    area2 = polygon_area2(points)
    if not area2:
        raise ValueError('expected a polygon with positive area')
    return (area2 - polygon_boundary_lattice_points(points) + 2) // 2


def circle_relation(a: Circle, b: Circle) -> int:
    """Classify containment (0), internal touch (1), crossing (2), external touch (3), separation (4).

    Concentric circles return 0. Point contact takes precedence as external.

    Time Complexity:
        O(1)

    Examples:
        >>> circle = Circle(Point(0, 0), 1)
        >>> circle_relation(circle, Circle(Point(2, 0), 1))  # External tangency
        3
    """
    u, v = a.denominator, b.denominator
    d2 = (a.center_num.scale(v) - b.center_num.scale(u)).norm2()
    if not d2:
        return 0
    x, y = a.radius_squared_num * v * v, b.radius_squared_num * u * u
    delta = d2 - x - y
    test = delta * delta - 4 * x * y
    if test < 0:
        return 2
    if delta >= 0:
        return 3 if test == 0 else 4
    return 1 if test == 0 else 0


def manhattan_distance(a: Point, b: Point) -> int:
    """Return the L1 distance.

    Time Complexity:
        O(1)

    Examples:
        >>> manhattan_distance(Point(0, 0), Point(3, -4))
        7
    """
    return abs(a.x - b.x) + abs(a.y - b.y)


def chebyshev_distance(a: Point, b: Point) -> int:
    """Return the L-infinity distance.

    Time Complexity:
        O(1)

    Examples:
        >>> chebyshev_distance(Point(0, 0), Point(3, -4))
        4
    """
    return max(abs(a.x - b.x), abs(a.y - b.y))


def manhattan_furthest_points(points: list[Point]) -> tuple[int, int]:
    """Return distinct indices maximizing Manhattan distance.

    Time Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> sorted(manhattan_furthest_points(triangle))
        [1, 2]
    """
    if len(points) < 2:
        raise ValueError('at least two points required')
    best, pair = 0, (0, 1)
    for sign in (-1, 1):
        scores = [p.x + sign * p.y for p in points]
        i = min(range(len(points)), key=scores.__getitem__)
        j = max(range(len(points)), key=scores.__getitem__)
        if scores[j] - scores[i] > best:
            best, pair = scores[j] - scores[i], (i, j)
    return pair


def convex_polygon_diameter(points: list[Point]) -> tuple[int, int, int]:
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
        ([1, 2], 25)
    """
    if not points:
        raise ValueError('points must not be empty')
    ids = [i for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
    if len(ids) > 1 and points[ids[0]] == points[ids[-1]]:
        ids.pop()
    if polygon_signed_area2(points) < 0:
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


def half_plane_intersection(lines: list[Line]) -> list[RationalPoint] | None:
    """Intersect closed left half-planes, returning rational vertices in CCW order.

    An empty intersection gives [], a point or segment gives one or two
    vertices, and any unbounded intersection gives None.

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
        a, b = line.start, line.end
        exact.append(RationalLine(RationalPoint(a.x, a.y), RationalPoint(b.x, b.y)))
    return rational_half_planes(exact)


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

    def squared(a: Point, b: Point) -> Rational:
        u = b - a
        if a * u >= 0:
            return Rational(a.norm2())
        if b * u <= 0:
            return Rational(b.norm2())
        return Rational((a @ b) ** 2, u.norm2())

    return min(squared(diff[i - 1], p) for i, p in enumerate(diff))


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
        4
    """

    __slots__ = ('_original',)

    def __init__(self, points: list[Point]):
        super().__init__(points, orient, Point(0, 0))
        self._original = points.copy()

    def max_dot_index(self, direction: Point) -> int:
        """Return one index maximizing the dot product with direction."""
        return self._support(direction.rotate90())

    def max_dot(self, direction: Point) -> int:
        """Return the maximum dot product with direction."""
        return self._original[self.max_dot_index(direction)] * direction

    def line_intersection(self, line: Line) -> list[RationalPoint]:
        """Return the endpoints of the intersection in directed line order.

        A miss gives [], a point contact one point, and an overlapping
        edge both endpoints. The line must have distinct endpoints.

        Time Complexity:
            O(log n)
        """
        a, b = line.start, line.end

        def exact(p: Point) -> RationalPoint:
            return RationalPoint(p.x, p.y)

        axis = RationalLine(exact(a), exact(b))
        hits = [
            exact(p) if p is q else rational_cross_point(axis, RationalLine(exact(p), exact(q)))
            for p, q in self._line_contacts(a, b)
        ]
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
        Rational(height * height, d.norm2())
        for _, d, _, _, height in box_supports(poly, Point.dot, Point.cross)
    )


def minimum_bounding_rectangle(points: list[Point]) -> list[RationalPoint]:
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
        return [RationalPoint(p.x, p.y) for p in poly]
    a, d, left, right, height = min(
        box_supports(poly, Point.dot, Point.cross),
        key=lambda t: Rational((t[3] - t[2]) * t[4], t[1].norm2()),
    )
    scale = d.norm2()
    origin = RationalPoint(a.x, a.y)
    u = RationalPoint(d.x, d.y)
    p = origin + u.scale(Rational(left, scale))
    q = origin + u.scale(Rational(right, scale))
    offset = u.rotate90().scale(Rational(height, scale))
    return [p, q, q + offset, p + offset]


def _finite_faces(points: list[Point], mesh: _DelaunayTriangulation) -> list[tuple[int, int, int]]:
    # Walk the face to the left of each directed edge. Keep one rotation
    # of each bounded triangle, excluding the exterior even for n == 3.
    result: list[tuple[int, int, int]] = []
    rev, cw, to = mesh.edge_rev, mesh.edge_cw, mesh.edge_to
    for e, enabled in enumerate(mesh.edge_enabled):
        if not enabled:
            continue
        a, b = to[rev[e]], to[e]
        if a >= b:
            continue
        f = cw[rev[e]]
        c = to[f]
        if a < c and cw[rev[cw[rev[f]]]] == e and orient(points[a], points[b], points[c]) > 0:
            result.append((a, b, c))
    return result


def delaunay_triangles(points: list[Point]) -> list[tuple[int, int, int]]:
    """Enumerate CCW faces of the triangulation used by delaunay_edges.

    Each triple starts at its smallest original index. Duplicate coordinates
    use their first occurrence. Collinear input has no bounded faces.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> faces = delaunay_triangles(triangle)
        >>> [sorted(face) for face in faces]
        [[0, 1, 2]]
    """
    return _finite_faces(points, _DelaunayTriangulation(points))


class VoronoiEdge(NamedTuple):
    """Dual of a site pair, parameterized by origin + t * direction.

    A finite edge ends at end. Otherwise t >= 0 for rays and t is any
    real number for a full bisector (is_line). Direction is primitive.

    Space Complexity:
        O(1)

    Examples:
        >>> diagram = voronoi_diagram([Point(0, 0), Point(2, 0)])
        >>> edge = diagram.edges[0]
        >>> edge.is_line, edge.end is None
        (True, True)
    """

    sites: tuple[int, int]
    origin: RationalPoint
    direction: Point
    end: RationalPoint | None
    is_line: bool


class VoronoiDiagram(NamedTuple):
    """Finite vertices, bisector edges and incident edge indices per input site.

    Cells are unordered lists. Duplicate sites share their representative's
    cell. A lone distinct site owns the whole plane and has no incident edges.

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> diagram = voronoi_diagram(triangle)
        >>> [len(cell) for cell in diagram.cells]
        [2, 2, 2]
    """

    vertices: list[RationalPoint]
    edges: list[VoronoiEdge]
    cells: list[list[int]]


def voronoi_diagram(points: list[Point]) -> VoronoiDiagram:
    """Construct the nearest-site Voronoi diagram with exact rational vertices.

    Cocircular faces share one vertex. Zero-length dual edges and duplicate
    site links are omitted. Collinear sites give complete bisectors.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> triangle = [Point(0, 0), Point(4, 0), Point(0, 3)]
        >>> diagram = voronoi_diagram(triangle)
        >>> len(diagram.vertices), len(diagram.edges)
        (1, 3)
    """
    mesh = _DelaunayTriangulation(points)
    vertices: dict[RationalPoint, RationalPoint] = {}
    left: dict[tuple[int, int], RationalPoint] = {}
    for i, j, k in _finite_faces(points, mesh):
        circle = Circle.from_three_points(points[i], points[j], points[k])
        x, y = circle.center_num.x, circle.center_num.y
        p = RationalPoint(Rational(x, circle.denominator), Rational(y, circle.denominator))
        p = vertices.setdefault(p, p)
        left[i, j] = left[j, k] = left[k, i] = p

    cells: list[list[int]] = [[] for _ in points]
    edges: list[VoronoiEdge] = []
    for i, j in mesh.get_edges():
        a, b = points[i], points[j]
        if a == b:
            continue
        start, end = left.get((i, j)), left.get((j, i))
        if start is not None and start == end:
            continue
        # From the left face move along the right normal, out of the hull
        # if the opposite face is missing.
        direction = primitive_direction((a - b).rotate90())
        whole = start is None and end is None
        if start is None:
            if end is None:
                start = RationalPoint(Rational(a.x + b.x, 2), Rational(a.y + b.y, 2))
            else:
                start, end, direction = end, None, -direction
        cells[i].append(len(edges))
        cells[j].append(len(edges))
        edges.append(VoronoiEdge((i, j), start, direction, end, whole))
    return VoronoiDiagram(list(vertices), edges, [cells[i] for i in mesh.mappings])


class DynamicConvexHull:
    """Maintain a multiset of integer points under arbitrary insertions and deletions.

    Do not mutate stored points. Length counts duplicates. Each internal
    AVL node stores only the two common tangents between its children.
    Updates cost O(log^2 n), location and support queries O(log n).

    Time Complexity:
        O(n log n) construction

    Space Complexity:
        O(n)

    Examples:
        >>> hull = DynamicConvexHull([Point(0, 0), Point(2, 0)])
        >>> hull.add(Point(1, 3))
        >>> hull.max_dot(Point(0, 1))
        3
        >>> hull.discard(Point(1, 3))
        True
        >>> hull.hull()
        [Point(0, 0), Point(2, 0)]
    """

    __slots__ = ('_counts', '_size', '_root')

    class _HullNode:
        """Leaf-oriented AVL node. Each chain crosses the split on one bridge."""

        __slots__ = ('lo', 'hi', 'height', 'children', 'bridges')

        def __init__(self, point: Point):
            self.lo = self.hi = point
            self.height = 1
            self.children: tuple[DynamicConvexHull._HullNode, DynamicConvexHull._HullNode] | None = None
            self.bridges = ((point, point), (point, point))

    @staticmethod
    def _bridge(
        left: DynamicConvexHull._HullNode, right: DynamicConvexHull._HullNode, upper: int
    ) -> tuple[Point, Point]:
        # Simultaneous binary search for the common supporting tangent. At
        # each step discard one child. On ties take the outermost endpoints.
        split = right.lo
        sign = 1 if upper else -1
        while left.children or right.children:
            a, b = left.bridges[upper]
            c, d = right.bridges[upper]
            s = sign * _det(a, b, c)
            if left.children and s >= 0:
                left = left.children[0]
            elif right.children and sign * _det(b, c, d) >= 0:
                right = right.children[1]
            elif not left.children:
                assert right.children
                right = right.children[0]
            elif not right.children:
                left = left.children[1]
            else:
                # Compare the intersection of ab and cd to the original split,
                # without division. Lexicographic order amounts to x + epsilon*y
                # for infinitesimal epsilon, so vertical edges work as well.
                t = sign * _det(b, a, d)
                x = s * (d.x - split.x) + t * (c.x - split.x)
                if s + t == 0 or x < 0 or (x == 0 and s * (d.y - split.y) + t * (c.y - split.y) < 0):
                    left = left.children[1]
                else:
                    right = right.children[0]
        return left.lo, right.lo

    def _join_hulls(
        self, left: DynamicConvexHull._HullNode, right: DynamicConvexHull._HullNode
    ) -> DynamicConvexHull._HullNode:
        node = DynamicConvexHull._HullNode(left.lo)
        node.hi = right.hi
        node.children = left, right
        node.height = max(left.height, right.height) + 1
        node.bridges = self._bridge(left, right, 0), self._bridge(left, right, 1)
        return node

    def _balance_hulls(
        self, left: DynamicConvexHull._HullNode, right: DynamicConvexHull._HullNode
    ) -> DynamicConvexHull._HullNode:
        if left.height > right.height + 1:
            assert left.children
            a, b = left.children
            if a.height >= b.height:
                return self._join_hulls(a, self._join_hulls(b, right))
            assert b.children
            c, d = b.children
            return self._join_hulls(self._join_hulls(a, c), self._join_hulls(d, right))
        if right.height > left.height + 1:
            assert right.children
            a, b = right.children
            if a.height <= b.height:
                return self._join_hulls(self._join_hulls(left, a), b)
            assert a.children
            c, d = a.children
            return self._join_hulls(self._join_hulls(left, c), self._join_hulls(d, b))
        return self._join_hulls(left, right)

    def _edit_hull(
        self, node: DynamicConvexHull._HullNode, p: Point, insert: bool
    ) -> DynamicConvexHull._HullNode | None:
        if not node.children:
            if not insert:
                return None
            leaf = DynamicConvexHull._HullNode(p)
            return self._join_hulls(leaf, node) if p < node.lo else self._join_hulls(node, leaf)
        left, right = node.children
        if p < right.lo:
            new_left = self._edit_hull(left, p, insert)
            return right if new_left is None else self._balance_hulls(new_left, right)
        new_right = self._edit_hull(right, p, insert)
        return left if new_right is None else self._balance_hulls(left, new_right)

    def __init__(self, points: list[Point] | None = None):
        self._counts: dict[Point, int] = {}
        self._size = 0
        self._root: DynamicConvexHull._HullNode | None = None
        if points:
            self._size = len(points)
            for p in points:
                self._counts[p] = self._counts.get(p, 0) + 1
            ordered = sorted(self._counts)

            def build(lo: int, hi: int) -> DynamicConvexHull._HullNode:
                if hi - lo == 1:
                    return DynamicConvexHull._HullNode(ordered[lo])
                mid = (lo + hi) // 2
                return self._join_hulls(build(lo, mid), build(mid, hi))

            self._root = build(0, len(ordered))

    def __len__(self) -> int:
        return self._size

    def count(self, p: Point) -> int:
        """Return the multiplicity of p."""
        return self._counts.get(p, 0)

    def add(self, p: Point) -> None:
        """Insert one copy of p."""
        count = self.count(p)
        if not count:
            self._root = DynamicConvexHull._HullNode(p) if self._root is None else self._edit_hull(self._root, p, True)
        self._counts[p] = count + 1
        self._size += 1

    def discard(self, p: Point) -> bool:
        """Remove one copy of p if present and report success."""
        count = self.count(p)
        if not count:
            return False
        if count == 1:
            assert self._root
            self._root = self._edit_hull(self._root, p, False)
            del self._counts[p]
        else:
            self._counts[p] = count - 1
        self._size -= 1
        return True

    def max_dot_point(self, direction: Point) -> Point:
        """Return one maximizing point. Empty input raises ValueError."""
        node = self._root
        if node is None:
            raise ValueError('empty hull')
        if direction.y == 0:
            return node.hi if direction.x > 0 else node.lo
        upper = int(direction.y > 0)
        while node.children:
            a, b = node.bridges[upper]
            node = node.children[int(a * direction < b * direction)]
        return node.lo

    def max_dot(self, direction: Point) -> int:
        """Return the maximum dot product. Empty input raises ValueError."""
        return self.max_dot_point(direction) * direction

    def locate(self, p: Point) -> int:
        """Return the same outside/boundary/inside code as contains_point_in_polygon."""
        root = self._root
        if root is None or p < root.lo or root.hi < p:
            return POINT_OUTSIDE_POLYGON
        result = POINT_INSIDE_POLYGON
        for upper in (0, 1):
            node = root
            while node.children:
                a, b = node.bridges[upper]
                if p < a:
                    node = node.children[0]
                elif b < p:
                    node = node.children[1]
                else:
                    side = orient(a, b, p)
                    if side == 0:
                        result = POINT_ON_POLYGON
                    elif (side > 0) == upper:
                        return POINT_OUTSIDE_POLYGON
                    break
            else:
                return POINT_ON_POLYGON
        return result

    def hull(self) -> list[Point]:
        """List strict CCW vertices starting at the lexicographic minimum.

        Time Complexity:
            O(min(n, h log(n + 1))) for h hull vertices
        """
        root = self._root
        if root is None:
            return []
        if not root.children:
            return [root.lo]

        def chain(upper: int) -> list[Point]:
            result: list[Point] = []

            def visit(node: DynamicConvexHull._HullNode, lo: Point, hi: Point) -> None:
                if lo == hi:
                    result.append(lo)
                    return
                assert node.children
                a, b = node.bridges[upper]
                if hi < b:
                    visit(node.children[0], lo, hi)
                elif a < lo:
                    visit(node.children[1], lo, hi)
                else:
                    visit(node.children[0], lo, a)
                    visit(node.children[1], b, hi)

            visit(root, root.lo, root.hi)
            return result

        return chain(0) + chain(1)[-2:0:-1]


__all__ = [
    'AffineTransform',
    'CLOCKWISE',
    'COUNTER_CLOCKWISE',
    'Circle',
    'ConvexPolygon',
    'DynamicConvexHull',
    'Line',
    'ONLINE_BACK',
    'ONLINE_FRONT',
    'ON_SEGMENT',
    'POINT_INSIDE_POLYGON',
    'POINT_ON_POLYGON',
    'POINT_OUTSIDE_POLYGON',
    'Point',
    'Segment',
    'VoronoiDiagram',
    'VoronoiEdge',
    'argsort',
    'ccw',
    'chebyshev_distance',
    'circle_relation',
    'closest_points',
    'contains_point_in_convex_polygon',
    'contains_point_in_polygon',
    'convex_hull',
    'convex_layers',
    'convex_polygon_diameter',
    'count_manhattan_intersections',
    'delaunay_edges',
    'delaunay_triangles',
    'euclidean_mst',
    'furthest_points',
    'half_plane_intersection',
    'is_convex_polygon',
    'is_orthogonal',
    'is_parallel',
    'lattice_points_on_segment',
    'line_coefficients',
    'manhattan_distance',
    'manhattan_furthest_points',
    'manhattan_mst',
    'minimum_bounding_rectangle',
    'minimum_enclosing_circle',
    'minkowski_sum',
    'orient',
    'point_pairs_within_distance',
    'polygon_area2',
    'polygon_boundary_lattice_points',
    'polygon_interior_lattice_points',
    'polygon_signed_area2',
    'primitive_direction',
    'squared_convex_polygon_distance',
    'squared_convex_polygon_width',
    'voronoi_diagram',
]
