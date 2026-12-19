import unittest
from itertools import combinations
from random import Random

from cplib.geometry import integer as gi, rational as gr, floating as gf
from cplib.mathematics.rational import Rational


def box(g, size):
    vertices = [g.Point(-size, -size), g.Point(size, -size), g.Point(size, size), g.Point(-size, size)]
    return [g.Line(vertices[i - 1], p) for i, p in enumerate(vertices)]


class AdvancedGeometryTest(unittest.TestCase):
    def test_half_planes(self):
        for g in (gi, gr, gf):
            P, L, solve = g.Point, g.Line, g.half_plane_intersection
            up = L(P(0, 0), P(0, 1))
            down = L(up.end, up.start)
            self.assertIsNone(solve([]))
            self.assertIsNone(solve([up, down]))
            self.assertEqual(solve([up, L(P(1, 0), P(1, -1))]), [])
            self.assertEqual(solve([L(P(0, 1), P(1, 1)), L(P(1, 0), P(0, 0))]), [])
            self.assertEqual(len(solve(box(g, 2) + [up, down])), 2)
            extra = [L(P(1, 0), P(0, 0)), L(P(0, 0), P(1, 0))]
            self.assertEqual(len(solve([up, down] + extra)), 1)
            self.assertEqual(len(solve(box(g, 2) * 2)), 4)
            wedge = [L(P(0, 0), P(1, 1)), L(P(0, 0), P(1, -1))]
            self.assertIsNone(solve(wedge))
            self.assertEqual(solve(wedge + [L(P(0, -1), P(-1, -1))]), [])
        tiny = Rational(1, 10**18)
        exact = gr.half_plane_intersection(box(gr, tiny))
        self.assertEqual(gr.polygon_area(exact), 4 * tiny * tiny)
        self.assertAlmostEqual(gf.polygon_area(gf.half_plane_intersection(box(gf, 1e-18))) / 1e-36, 4)
        rng = Random(42)
        for _ in range(160):
            lines = box(gr, 10)
            for _ in range(9):
                a, b = [gr.Point(rng.randrange(-8, 9), rng.randrange(-8, 9)) for _ in range(2)]
                if a != b:
                    lines.append(gr.Line(a, b))
            rng.shuffle(lines)
            candidates = []
            for a, b in combinations(lines, 2):
                if not gr.is_parallel(a, b):
                    p = gr.cross_point(a, b)
                    if all(gr.orient(line.start, line.end, p) >= 0 for line in lines):
                        candidates.append(p)
            self.assertEqual(
                gr.half_plane_intersection(lines), [candidates[i] for i in gr.convex_hull(candidates)]
            )

    def test_polygon_distance(self):
        for k in (1e-18, 1e18):
            a1 = [gf.Point(0, 0), gf.Point(0, k)]
            b1 = [gf.Point(k, 0), gf.Point(k, k)]
            self.assertAlmostEqual(gf.convex_polygon_distance(a1, b1) / k, 1.0)
            self.assertAlmostEqual(gf.convex_polygon_distance(a1[:1], b1[:1]) / k, 1.0)
        rng = Random(23)
        for _ in range(180):
            polys = []
            for dx in (0, rng.randrange(0, 20)):
                pts = [
                    gi.Point(rng.randrange(10) + dx, rng.randrange(10)) for _ in range(rng.randrange(1, 11))
                ]
                polys.append([pts[i] for i in gi.convex_hull(pts)])
            a, b = polys
            c, d = [[gr.Point(p.x, p.y) for p in poly] for poly in polys]
            expected = min(
                gr.squared_distance_ss(gr.Segment(c[i - 1], p), gr.Segment(d[j - 1], q))
                for i, p in enumerate(c)
                for j, q in enumerate(d)
            )
            if gi.contains_point_in_polygon(a, b[0]) or gi.contains_point_in_polygon(b, a[0]):
                expected = Rational(0)
            self.assertEqual(gi.squared_convex_polygon_distance(a, b[::-1]), expected)
            self.assertEqual(gr.squared_convex_polygon_distance(d, c), expected)
            e, f = [[gf.Point(p.x, p.y) for p in poly] for poly in polys]
            self.assertAlmostEqual(gf.convex_polygon_distance(e, f) ** 2, float(expected))
        with self.assertRaises(ValueError):
            gi.squared_convex_polygon_distance([], [gi.Point(1, 1)])

    def test_queries(self):
        rng = Random(75)
        for _ in range(100):
            pts = [gi.Point(rng.randrange(-7, 8), rng.randrange(-7, 8)) for _ in range(rng.randrange(1, 26))]
            hull = [pts[i] for i in gi.convex_hull(pts)]
            pivot = rng.randrange(len(hull))
            hull = hull[pivot:] + hull[:pivot]
            if rng.randrange(2):
                hull.reverse()
            for g in (gi, gr, gf):
                vs = [g.Point(p.x, p.y) for p in hull]
                index = g.ConvexPolygon(vs)
                for d in [gi.Point(0, 0), *hull] + [
                    gi.Point(rng.randrange(-11, 12), rng.randrange(-11, 12)) for _ in range(18)
                ]:
                    q = g.Point(d.x, d.y)
                    best = max(p * d for p in hull)
                    self.assertEqual(index.max_dot(q), best)
                    self.assertEqual(hull[index.max_dot_index(q)] * d, best)
                    if gi.contains_point_in_polygon(hull, d):
                        with self.assertRaises(ValueError):
                            index.tangents(q)
                    else:
                        i, j = index.tangents(q)
                        self.assertTrue(all(gi.orient(d, hull[i], p) >= 0 for p in hull))
                        self.assertTrue(all(gi.orient(d, hull[j], p) <= 0 for p in hull))
        box_query = gi.ConvexPolygon([line.start for line in box(gi, 1)])
        self.assertEqual(box_query.tangents(gi.Point(2, -1)), (3, 2))
        with self.assertRaises(ValueError):
            gi.ConvexPolygon([])
        with self.assertRaises(ValueError):
            gi.ConvexPolygon([gi.Point(i, 0) for i in range(3)])

    def test_rectangles(self):
        rng = Random(364)
        for _ in range(240):
            pts = [gi.Point(rng.randint(-20, 20), rng.randint(-20, 20)) for _ in range(rng.randint(3, 24))]
            hull = [pts[i] for i in gi.convex_hull(pts, True)]
            areas, widths = [], []
            for i, a in enumerate(hull):
                u = hull[i - 1] - a
                if not u.norm2():
                    continue
                xs = [u * p for p in hull]
                ys = [u @ p for p in hull]
                h = max(ys) - min(ys)
                widths.append(Rational(h * h, u.norm2()))
                areas.append(Rational(h * (max(xs) - min(xs)), u.norm2()))
            if not areas:
                continue
            for g in (gi, gr, gf):
                poly = [g.Point(p.x, p.y) for p in hull[::-1]]
                rect = g.minimum_bounding_rectangle(poly)
                if g == gf:
                    self.assertAlmostEqual(gf.convex_polygon_width(poly) ** 2, float(min(widths)))
                    self.assertAlmostEqual(gf.polygon_area(rect), float(min(areas)))
                else:
                    self.assertEqual(g.squared_convex_polygon_width(poly), min(widths))
                    self.assertEqual(gr.polygon_area(rect), min(areas))
                    if len(rect) == 4:
                        self.assertEqual((rect[0] - rect[1]) * (rect[1] - rect[2]), 0)
                        for p in hull:
                            self.assertTrue(gr.contains_point_in_polygon(rect, gr.Point(p.x, p.y)))
        self.assertEqual(gi.minimum_bounding_rectangle([]), [])
        self.assertEqual(gi.squared_convex_polygon_width([gi.Point(0, 0)]), 0)

    def test_voronoi(self):
        P = gi.Point
        rng = Random(41)
        cases = [
            [],
            [P(0, 0)] * 5,
            [P(i, 3 * i) for i in range(6)],
            [P(x, y) for x in range(-5, 6) for y in range(-5, 6) if x * x + y * y == 25],
            [P(x, y) for x in range(4) for y in range(4)],
        ]
        cases += [
            [P(rng.randrange(-6, 7), rng.randrange(-6, 7)) for _ in range(rng.randrange(3, 19))]
            for _ in range(180)
        ]
        for pts in cases:
            faces = gi.delaunay_triangles(pts)
            diagram = gi.voronoi_diagram(pts)
            boundary = gi.convex_hull(pts, True)
            n = len(set(pts))
            collinear = len(gi.convex_hull(pts)) < 3
            self.assertEqual(len(faces), 0 if collinear else 2 * n - 2 - len(boundary), pts)
            self.assertEqual(len(faces), len(set(faces)))
            for i, j, k in faces:
                self.assertEqual(i, min(i, j, k))
                self.assertEqual(gi.orient(pts[i], pts[j], pts[k]), 1)
                circle = gi.Circle.from_three_points(pts[i], pts[j], pts[k])
                self.assertFalse(any(circle.contains(p) and not circle.on_circle(p) for p in pts))
            self.assertEqual(len(diagram.edges), max(0, n + len(diagram.vertices) - 1))
            self.assertEqual(sum(e.is_line for e in diagram.edges), max(n - 1, 0) if collinear else 0)
            self.assertEqual(
                sum(e.end is None and not e.is_line for e in diagram.edges), 0 if collinear else len(boundary)
            )
            sites = [gr.Point(p.x, p.y) for p in pts]
            for i, p in enumerate(pts):
                self.assertEqual(diagram.cells[i], diagram.cells[pts.index(p)])
            for idx, e in enumerate(diagram.edges):
                u, v = e.sites
                self.assertIn(idx, diagram.cells[u])
                self.assertIn(idx, diagram.cells[v])
                direction = gr.Point(e.direction.x, e.direction.y)
                if e.end is not None:
                    self.assertTrue((e.end - e.origin) * direction > 0)
                    samples = [e.origin, e.end]
                else:
                    samples = [e.origin, e.origin + direction.scale(10000)]
                for p in samples:
                    ds = [gr.Point.squared_distance(p, q) for q in sites]
                    self.assertEqual(ds[u], ds[v])
                    self.assertEqual(ds[u], min(ds))

    def test_union(self):
        from math import pi, sqrt

        def circle(x, y, r=1):
            return gf.Circle(gf.Point(x, y), r)

        area = gf.circle_union_area
        a = circle(0, 0)
        self.assertEqual(area([]), 0)
        self.assertEqual(area([a, a, circle(0.5, 0, 0.5), circle(9, 4, 0)]), pi)
        self.assertEqual(area([a, circle(2, 0)]), 2 * pi)
        # A unit disk centered on the rim of a much larger one.
        overlap = pi * (10000**2 + 1) - area([circle(0, 0, 10000), circle(10000, 0)])
        self.assertAlmostEqual(overlap, 1.5707629934615557, delta=1e-7)
        expected = 1.5 * pi + sqrt(3)
        for k in (1e-18, 1, 1e18):
            self.assertAlmostEqual(
                area([circle(0, 0, k), circle(k, 0, k), circle(k / 2, k * sqrt(3) / 2, k)]) / (k * k),
                expected,
                places=12,
            )
        self.assertAlmostEqual(
            area([circle(x + i, 0) for x in (-1e14, 1e14) for i in range(3)]),
            2 * (3 * pi - 2 * gf.circle_circle_intersection_area(a, circle(1, 0))),
            places=12,
        )
        rng = Random(18)
        for _ in range(100):
            b = circle(rng.random() * 3, rng.random() * 3, 2 * rng.random())
            self.assertAlmostEqual(
                area([a, b]), pi * (1 + b.radius**2) - gf.circle_circle_intersection_area(a, b), places=11
            )

        # Vertical slices give an independent check, including holes.
        for _ in range(14):
            disks = [circle(rng.uniform(-2, 2), rng.uniform(-2, 2), rng.random()) for _ in range(8)]
            total = 0.0
            step = 6 / 8192
            for i in range(8192):
                x = -3 + (i + 0.5) * step
                spans = []
                for c in disks:
                    h2 = c.radius**2 - (x - c.center.x) ** 2
                    if h2 > 0:
                        spans.append((c.center.y - sqrt(h2), c.center.y + sqrt(h2)))
                top = -3
                for lo, hi in sorted(spans):
                    total += max(0, hi - max(lo, top))
                    top = max(top, hi)
            self.assertAlmostEqual(area(disks), total * step, delta=0.00015)

    def test_dynamic(self):
        rng = Random(456)
        P = gi.Point

        def point():
            return P(rng.randrange(-10, 11), rng.randrange(-10, 11))

        def check():
            poly = [points[i] for i in gi.convex_hull(points)]
            self.assertEqual(dynamic.hull(), poly)
            self.assertEqual(len(dynamic), len(points))
            for p in [point(), P(0, 0), P(0, -1), P(1, 0), points[-1] if points else P(0, 1)]:
                self.assertEqual(dynamic.locate(p), gi.contains_point_in_polygon(poly, p))
                self.assertEqual(dynamic.count(p), points.count(p))
                if poly:
                    self.assertIn(dynamic.max_dot_point(p), points)
                    self.assertEqual(dynamic.max_dot(p), max(q * p for q in points))
                else:
                    with self.assertRaises(ValueError):
                        dynamic.max_dot(p)

        points = []
        dynamic = gi.DynamicConvexHull()
        check()
        for _ in range(2000):
            if not points or rng.randrange(100) < 52:
                p = point()
                points.append(p)
                dynamic.add(p)
            else:
                p = points.pop(rng.randrange(len(points)))
                self.assertTrue(dynamic.discard(p))
            check()
        for data in [
            [P(3, x) for x in range(80)],
            [P(x, x * x) for x in range(-60, 60)],
            [P(x * 10**18, x) for x in range(60)],
            [point() for _ in range(200)],
        ]:
            points = []
            dynamic = gi.DynamicConvexHull()
            for p in data:
                dynamic.add(p)
                points.append(p)
                check()
            dynamic = gi.DynamicConvexHull(points)
            check()
            rng.shuffle(points)
            while points:
                self.assertTrue(dynamic.discard(points.pop()))
                check()
            self.assertFalse(dynamic.discard(P(0, 0)))

    def test_grid_subsets(self):
        # Gray-code order adds or removes exactly one grid point per step.
        grid = [gi.Point(x, y) for x in range(-1, 2) for y in range(-1, 2)]
        dynamic = gi.DynamicConvexHull()
        for i in range(1, 1 << len(grid)):
            mask = i ^ (i >> 1)
            bit = i & -i
            p = grid[bit.bit_length() - 1]
            if mask & bit:
                dynamic.add(p)
            else:
                self.assertTrue(dynamic.discard(p))
            points = [q for j, q in enumerate(grid) if mask >> j & 1]
            hull = [points[j] for j in gi.convex_hull(points)]
            self.assertEqual(dynamic.hull(), hull)
            index = gi.ConvexPolygon(hull)
            for q in grid:
                self.assertEqual(dynamic.locate(q), gi.contains_point_in_polygon(hull, q))
                self.assertEqual(dynamic.max_dot(q), max(p * q for p in points))
                if not dynamic.locate(q):
                    left, right = index.tangents(q)
                    for vertex, side in ((hull[left], 1), (hull[right], -1)):
                        for v in hull:
                            turn = gi.orient(q, vertex, v)
                            self.assertGreaterEqual(side * turn, 0)
                            if not turn:
                                self.assertLessEqual((vertex - q).norm2(), (v - q).norm2())
