"""Combinatorial steps shared by the three coordinate representations."""

from collections.abc import Callable, Iterator
from typing import Generic, Protocol, Self, TypeVar

from cplib.mathematics.rational import Rational

_P = TypeVar('_P')
_C = TypeVar('_C')


def build_hull_indices(
    points: list[_P],
    order: list[int] | range,
    orient: Callable[[_P, _P, _P], int],
    keep_collinear: bool,
    same: Callable[[_P, _P], bool] = lambda a, b: a == b,
) -> list[int]:
    """Construct both chains given indices in stable lexicographic order.

    Time Complexity: O(n)
    """
    # A stable lexicographic order selects the first index at each coordinate.
    unique: list[int] = []
    for i in order:
        if not unique or not same(points[i], points[unique[-1]]):
            unique.append(i)
    if len(unique) <= 2:
        return unique
    if keep_collinear and all(orient(points[unique[0]], points[unique[-1]], points[i]) == 0 for i in unique):
        return unique
    result: list[int] = []
    for indices in (unique, unique[::-1]):
        chain: list[int] = []
        for i in indices:
            while len(chain) >= 2:
                turn = orient(points[chain[-2]], points[chain[-1]], points[i])
                if turn > 0 or (keep_collinear and turn == 0):
                    break
                chain.pop()
            chain.append(i)
        result.extend(chain[:-1])
    return result


def locate_convex(
    points: list[_P], point: _P, orient: Callable[[_P, _P, _P], int], on_segment: Callable[[_P, _P, _P], bool]
) -> int:
    """Locate a point in a strictly convex polygon by binary search.

    Time Complexity: O(log n)
    """
    n = len(points)
    if n < 3:
        return int(n > 0 and on_segment(points[0], points[-1], point))
    a = points[0]
    direction = orient(a, points[1], points[-1])
    if not direction:
        raise ValueError('expected a strictly convex polygon')
    lo, hi = 1, n - 1
    left = direction * orient(a, points[lo], point)
    right = direction * orient(a, points[hi], point)
    if on_segment(a, points[lo], point) or on_segment(a, points[hi], point):
        return 1
    if left == 0 or right == 0:
        return 0
    if left < 0 or right > 0:
        return 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if direction * orient(a, points[mid], point) >= 0:
            lo = mid
        else:
            hi = mid
    if on_segment(points[lo], points[hi], point):
        return 1
    return 1 + direction * orient(points[lo], points[hi], point)


def incremental_circle(
    points: list[_P],
    single: Callable[[_P], _C],
    pair: Callable[[_P, _P], _C],
    triple: Callable[[_P, _P, _P], _C],
    contains: Callable[[_C, _P], bool],
) -> _C:
    """Compute a minimum enclosing circle from points in random order.

    Time Complexity: Expected O(n)
    """
    # The caller shuffles a copy. Each nested scan fixes one more boundary point.
    if not points:
        raise ValueError('at least one point is required')
    circle = single(points[0])
    for i in range(1, len(points)):
        p = points[i]
        if contains(circle, p):
            continue
        circle = single(p)
        for j in range(i):
            q = points[j]
            if contains(circle, q):
                continue
            circle = pair(p, q)
            for k in range(j):
                r = points[k]
                if not contains(circle, r):
                    circle = triple(p, q, r)
    return circle


def caliper_pairs(
    n: int, i: int, j: int, advance_j: Callable[[int, int, int, int], bool]
) -> Iterator[tuple[int, int]]:
    """Yield candidate antipodal pairs in a convex polygon.

    Time Complexity: O(n)
    """
    # Start at opposite extreme vertices. Bound each sweep independently
    # so rounding near parallel edges cannot force a second revolution.
    yield i, j
    steps_i = steps_j = 0
    while steps_i < n or steps_j < n:
        ni = (i + 1) % n
        nj = (j + 1) % n
        if steps_i == n or (steps_j < n and advance_j(i, ni, j, nj)):
            j = nj
            steps_j += 1
        else:
            i = ni
            steps_i += 1
        yield i, j


def consistent_turns(
    points: list[_P], orient: Callable[[_P, _P, _P], int], allow_collinear: bool, allow_degenerate: bool
) -> bool:
    """Check local turns of a simple polygon in cyclic order.

    Time Complexity: O(n)
    """
    if len(points) < 3:
        return False
    direction = 0
    for i, p in enumerate(points):
        turn = orient(points[i - 2], points[i - 1], p)
        if (turn == 0 and not allow_collinear) or turn * direction < 0:
            return False
        if turn:
            direction = turn
    return direction != 0 or allow_degenerate


class _Vector(Protocol):
    def __add__(self, other: Self) -> Self: ...
    def __sub__(self, other: Self) -> Self: ...
    def __lt__(self, other: Self, /) -> bool: ...


_V = TypeVar('_V', bound=_Vector)


def canonical_polygon(points: list[_V], orient: Callable[[_V, _V, _V], int]) -> list[_V]:
    poly: list[_V] = []
    for p in points:
        if not poly or poly[-1] < p or p < poly[-1]:
            poly.append(p)
    if len(poly) > 1 and not (poly[0] < poly[-1] or poly[-1] < poly[0]):
        poly.pop()
    if len(poly) <= 2:
        return sorted(poly)
    corners: list[_V] = []
    turn = 0
    for i, p in enumerate(poly):
        side = orient(poly[i - 1], p, poly[(i + 1) % len(poly)])
        if side:
            corners.append(p)
            turn = side
    if not corners:
        return [min(poly), max(poly)]
    if turn < 0:
        corners.reverse()
    start = min(range(len(corners)), key=corners.__getitem__)
    return corners[start:] + corners[:start]


def merge_convex_edges(
    first: list[_V], second: list[_V], orient: Callable[[_V, _V, _V], int], zero: _V
) -> list[_V]:
    """Merge edge directions for a Minkowski sum of two convex polygons.

    Time Complexity: O(n + m)
    """

    if not first or not second:
        return []
    a, b = canonical_polygon(first, orient), canonical_polygon(second, orient)
    n, m = len(a), len(b)
    if n == 1:
        return [a[0] + q for q in b]
    if m == 1:
        return [p + b[0] for p in a]
    result: list[_V] = []
    i = j = 0
    while i < n or j < m:
        result.append(a[i % n] + b[j % m])
        if i == n:
            j += 1
            continue
        if j == m:
            i += 1
            continue
        u, v = a[(i + 1) % n] - a[i], b[(j + 1) % m] - b[j]
        # The first chain has lexicographically positive edges. Merge
        # parallel edges only if they traverse the same half-turn.
        if (u < zero) != (v < zero):
            turn = -1 if u < zero else 1
        else:
            turn = orient(zero, u, v)
        if turn >= 0:
            i += 1
        if turn <= 0:
            j += 1
    return result


class ConvexQueries(Generic[_V]):
    """Logarithmic queries on a nonempty, strictly convex cyclic polygon.

    Query indices refer to the original input. Do not mutate coordinates.
    """

    __slots__ = ('_points', '_indices', '_turn', '_zero')

    def __init__(self, points: list[_V], turn: Callable[[_V, _V, _V], int], zero: _V):
        n = len(points)
        if not n:
            raise ValueError('empty polygon')
        start = min(range(n), key=points.__getitem__)
        step = turn(points[0], points[1], points[2]) if n >= 3 else 1
        if not step or n == 2 and not (points[0] < points[1] or points[1] < points[0]):
            raise ValueError('expected distinct vertices of a strict convex polygon')
        self._indices = [(start + step * k) % n for k in range(n)]
        poly = self._points = [points[i] for i in self._indices]
        if n >= 3 and any(turn(poly[i - 2], poly[i - 1], poly[i]) <= 0 for i in range(n)):
            raise ValueError('expected a strict convex polygon in cyclic order')
        self._turn = turn
        self._zero = zero

    def _support(self, target: _V) -> int:
        return self._indices[self._support_position(target)]

    def _support_position(self, target: _V, edge_turn: Callable[[_V, _V], int] | None = None) -> int:
        # CCW edges from the lexical minimum start in the positive half
        # and traverse each half-turn once. Find the first edge >= target.
        poly, z = self._points, self._zero
        n = len(poly)
        if n == 1 or not (z < target or target < z):
            return 0
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            p, q = poly[mid], poly[(mid + 1) % n]
            if (q < p) != (target < z):
                before = target < z
            elif edge_turn is not None:
                before = edge_turn(p, q) > 0
            else:
                before = self._turn(z, q - p, target) > 0
            if before:
                lo = mid + 1
            else:
                hi = mid
        return lo % n

    def _line_contacts(
        self, a: _V, b: _V, edge_turn: Callable[[_V, _V], int] | None = None
    ) -> list[tuple[_V, _V]]:
        # (p,p) denotes a vertex, (p,q) a proper crossing of the edge pq.
        if not (a < b or b < a):
            raise ValueError('line endpoints must be distinct')
        poly, n = self._points, len(self._points)

        def side(i: int) -> int:
            return self._turn(a, b, poly[i % n])

        if n < 3:
            hits = [(p, p) for p in poly if not self._turn(a, b, p)]
            if n == 2 and side(0) * side(1) < 0:
                hits.append((poly[0], poly[1]))
            return hits

        # The signed distance is monotone on each chain between supports.
        low = self._support_position(b - a, edge_turn)
        reverse: Callable[[_V, _V], int] | None = None if edge_turn is None else lambda p, q: -edge_turn(p, q)
        high = self._support_position(a - b, reverse)
        if side(low) > 0 or side(high) < 0:
            return []
        for i in (low, high):
            if side(i) == 0:
                hits = [(poly[i], poly[i])]
                for j in ((i - 1) % n, (i + 1) % n):
                    if side(j) == 0:
                        hits.append((poly[j], poly[j]))
                return hits

        def crossing(lo: int, hi: int) -> tuple[_V, _V]:
            sign = side(lo)
            if hi < lo:
                hi += n
            while hi - lo > 1:
                mid = (lo + hi) // 2
                value = side(mid)
                if not value:
                    p = poly[mid % n]
                    return p, p
                if value == sign:
                    lo = mid
                else:
                    hi = mid
            return poly[lo % n], poly[hi % n]

        return [crossing(low, high), crossing(high, low)]

    def tangents(self, point: _V) -> tuple[int, int]:
        """Return (left, right) tangent vertex indices for an exterior point.

        The polygon lies to the left of the first ray from point and to the
        right of the second. Collinear contacts use the nearer vertex.
        Interior or boundary points raise ValueError.
        Time Complexity: O(log n)
        """
        poly, turn = self._points, self._turn
        n = len(poly)
        a = poly[0]
        if n <= 2:
            side = turn(point, a, poly[-1])
            if not side:
                if point < a or poly[-1] < point:
                    k = self._indices[0 if point < a else -1]
                    return k, k
                raise ValueError('expected an exterior point')
            i, j = self._indices
            return (i, j) if side > 0 else (j, i)

        def visible(k: int) -> bool:
            return turn(poly[k % n], poly[(k + 1) % n], point) < 0

        # Visible edges form one cyclic interval. If the two edges at a
        # agree, locate the edge hit by the ray towards or away from point.
        front = visible(0)
        other = n - 1
        if front == visible(other):
            lo, hi = 1, n - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                side = turn(a, poly[mid], point)
                if side <= 0 if front else side >= 0:
                    lo = mid
                else:
                    hi = mid
            other = lo
            if visible(other) == front:
                raise ValueError('expected an exterior point')

        def transition(lo: int, hi: int, state: bool) -> int:
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if visible(mid) == state:
                    lo = mid
                else:
                    hi = mid
            return self._indices[hi % n]

        first = transition(0, other, front)
        second = transition(other, n, not front)
        return (first, second) if front else (second, first)


class _Ordered(Protocol):
    def __lt__(self, other: Self, /) -> bool: ...


_S = TypeVar('_S', bound=_Ordered)


def box_supports(
    poly: list[_V], dot: Callable[[_V, _V], _S], cross: Callable[[_V, _V], _S]
) -> Iterator[tuple[_V, _V, _S, _S, _S]]:
    """Sweep three supports opposite each edge of a canonical strict polygon."""
    n = len(poly)
    base = poly[1] - poly[0]
    left = min(range(n), key=lambda i: dot(base, poly[i] - poly[0]))
    right = max(range(n), key=lambda i: dot(base, poly[i] - poly[0]))
    top = max(range(n), key=lambda i: cross(base, poly[i] - poly[0]))
    # Each support travels forward by at most one revolution.
    end_left, end_right, end_top = left + n, right + n, top + n
    for i, a in enumerate(poly):
        d = poly[(i + 1) % n] - a
        while left < end_left and dot(d, poly[(left + 1) % n] - a) < dot(d, poly[left % n] - a):
            left += 1
        while right < end_right and dot(d, poly[right % n] - a) < dot(d, poly[(right + 1) % n] - a):
            right += 1
        while top < end_top and cross(d, poly[top % n] - a) < cross(d, poly[(top + 1) % n] - a):
            top += 1
        yield a, d, dot(d, poly[left % n] - a), dot(d, poly[right % n] - a), cross(d, poly[top % n] - a)


_Number = TypeVar('_Number', int, float, Rational)
_Coord = TypeVar('_Coord', covariant=True)


class Coordinates(Protocol[_Coord]):
    @property
    def x(self) -> _Coord: ...

    @property
    def y(self) -> _Coord: ...


class AffineMap(Generic[_Number]):
    """Two rows of a linear map followed by a translation."""

    __slots__ = ('a', 'b', 'c', 'd', 'tx', 'ty')

    @staticmethod
    def _scalar(x: _Number | int, /) -> _Number:
        raise NotImplementedError

    def __init__(
        self,
        a: _Number | int = 1,
        b: _Number | int = 0,
        c: _Number | int = 0,
        d: _Number | int = 1,
        tx: _Number | int = 0,
        ty: _Number | int = 0,
    ):
        convert = self._scalar
        self.a, self.b = convert(a), convert(b)
        self.c, self.d = convert(c), convert(d)
        self.tx, self.ty = convert(tx), convert(ty)

    @classmethod
    def translation(cls, dx: _Number | int, dy: _Number | int) -> Self:
        """Translate by (dx, dy)."""
        return cls(tx=dx, ty=dy)

    @classmethod
    def scaling(cls, sx: _Number | int, sy: _Number | int | None = None) -> Self:
        """Scale about the origin, uniformly if sy is omitted."""
        return cls(a=sx, d=sx if sy is None else sy)

    @classmethod
    def rotation90(cls, turns: int = 1) -> Self:
        """Rotate about the origin by the given number of CCW quarter turns."""
        x, y = ((1, 0), (0, 1), (-1, 0), (0, -1))[turns % 4]
        return cls(x, -y, y, x)

    def determinant(self) -> _Number:
        """Return the signed area multiplier."""
        return self.a * self.d - self.b * self.c

    def __matmul__(self, other: Self) -> Self:
        """Compose maps. (f @ g)(p) applies g first, then f."""
        a, b, c, d = self.a, self.b, self.c, self.d
        return type(self)(
            a * other.a + b * other.c,
            a * other.b + b * other.d,
            c * other.a + d * other.c,
            c * other.b + d * other.d,
            a * other.tx + b * other.ty + self.tx,
            c * other.tx + d * other.ty + self.ty,
        )
