import math
import unittest
from fractions import Fraction
from itertools import product
from random import Random

from cplib.geometry import floating as gf, integer as gi, rational as gr
from cplib.mathematics.rational import Rational
from test.regression.test_geometry_exact_contracts import coord, cross, segments_meet
from test.regression.test_geometry_floating_polygons import winding


class GeometryExtensionsTest(unittest.TestCase):
    def test_polygon_queries_and_calipers(self):
        rng = Random(32)
        for _ in range(120):
            raw = [(rng.randint(-6, 6), rng.randint(-6, 6)) for _ in range(rng.randrange(16))]
            for g in (gi, gr, gf):
                points = [g.Point(*p) for p in raw]
                indices = g.convex_hull(points)
                poly = [points[i] for i in indices]
                coords = [raw[i] for i in indices]
                self.assertEqual(g.is_convex_polygon(poly), len(indices) >= 3)
                for q in coords + [(rng.randint(-8, 8), rng.randint(-8, 8)) for _ in range(5)]:
                    expected = winding(coords, q)
                    for order in (poly, poly[::-1]):
                        self.assertEqual(g.contains_point_in_polygon(order, g.Point(*q)), expected)
                        self.assertEqual(g.contains_point_in_convex_polygon(order, g.Point(*q)), expected)
                boundary = [points[i] for i in g.convex_hull(points, keep_collinear=True)]
                if not points:
                    with self.assertRaises(ValueError):
                        g.convex_polygon_diameter([])
                    continue
                best = max((x - u) ** 2 + (y - v) ** 2 for x, y in raw for u, v in raw)
                for order in (boundary, boundary[::-1], boundary + boundary[:1]):
                    i, j, d = g.convex_polygon_diameter(order)
                    self.assertEqual(d, best)
                    self.assertEqual(g.Point.squared_distance(order[i], order[j]), d)

    def test_integer_lattice_and_distances(self):
        P = gi.Point
        polygon = [P(0, 0), P(6, 0), P(0, 4)]
        self.assertEqual(gi.polygon_signed_area2(polygon), 24)
        self.assertEqual(gi.polygon_signed_area2(polygon[::-1]), -24)
        self.assertEqual(gi.polygon_boundary_lattice_points(polygon), 12)
        self.assertEqual(gi.polygon_interior_lattice_points(polygon), 7)
        self.assertEqual(gi.lattice_points_on_segment(gi.Segment(*polygon[1:])), 3)
        self.assertEqual(gi.lattice_points_on_segment(gi.Segment(polygon[0], polygon[0])), 1)
        self.assertEqual(gi.primitive_direction(P(-6, 4)), P(-3, 2))
        for a, b in (polygon[1:], polygon[1:][::-1]):
            self.assertEqual(gi.line_coefficients(gi.Line(a, b)), (2, 3, -12))
        self.assertEqual(gi.Segment(P(0, 0), P(10**200, 0)).length(), 1e200)
        self.assertEqual(gi.chebyshev_distance(*polygon[1:]), 6)
        i, j = gi.manhattan_furthest_points(polygon)
        self.assertEqual(gi.manhattan_distance(polygon[i], polygon[j]), 10)
        with self.assertRaises(ValueError):
            gi.primitive_direction(P(0, 0))

    def test_orientation_and_disks(self):
        for g in (gi, gr, gf):
            P = g.Point
            collinear = [P(-2, 1), P(2, 1), P(1, 1)]
            self.assertFalse(g.is_convex_polygon(collinear))
            self.assertTrue(g.is_convex_polygon(collinear, allow_degenerate=True))
            self.assertFalse(g.is_convex_polygon(collinear, False, allow_degenerate=True))
            n = 10**9
            self.assertEqual(g.orient(P(0, 0), P(n, n - 1), P(n - 1, n - 2)), -1)
            for x, expected in [(-1, 2), (1, 0), (3, -2)]:
                self.assertEqual(g.ccw(P(0, 0), P(2, 0), P(x, 0)), expected)
            a = g.Line(P(0, 0), P(1, 2))
            self.assertTrue(g.is_parallel(a, g.Line(P(2, 1), P(4, 5))))
            self.assertTrue(g.is_orthogonal(a, g.Line(P(1, 0), P(-1, 1))))
            for x, y, r, s in product(range(4), repeat=4):
                result = g.circle_relation(g.Circle(P(0, 0), r), g.Circle(P(x, y), s))
                self.assertEqual(
                    result, gf.circle_relation(gf.Circle(gf.Point(0, 0), r), gf.Circle(gf.Point(x, y), s))
                )
        a, b = gi.Circle.from_diameter(gi.Point(0, 0), gi.Point(1, 1)), gi.Circle.from_diameter(
            gi.Point(1, 1), gi.Point(2, 2)
        )
        self.assertEqual(gi.circle_relation(a, b), 3)
        rng = Random(871)
        for _ in range(500):
            points = [
                gr.Point(
                    *(Rational(rng.randint(-(10**18), 10**18), rng.randint(1, 10**18)) for _ in range(2))
                )
                for _ in range(3)
            ]
            det = cross(*(coord(p) for p in points))
            self.assertEqual(gr.orient(*points), (det > 0) - (det < 0))

    def test_segments_and_rational_constructions(self):
        rng = Random(87)
        for _ in range(500):
            raw = [(Fraction(rng.randint(-3, 3)), Fraction(rng.randint(-3, 3))) for _ in range(4)]
            for g in (gr, gf):
                a, b, c, d = [g.Point(int(x), int(y)) for x, y in raw]
                first, second = g.Segment(a, b), g.Segment(c, d)
                intersection = g.segment_intersection(first, second)
                self.assertEqual(intersection is not None, segments_meet(*raw))
                if intersection is not None:
                    for p in (
                        [intersection]
                        if isinstance(intersection, g.Point)
                        else [intersection.start, intersection.end]
                    ):
                        self.assertTrue(first.contains(p) and second.contains(p))
        P = gr.Point
        s = gr.Segment(P(0, 0), P(2, 1))
        self.assertEqual(gr.projection(s, P(1, 0)), P(Rational(4, 5), Rational(2, 5)))
        self.assertEqual(gr.reflection(s, P(1, 0)), P(Rational(3, 5), Rational(4, 5)))
        self.assertEqual(gr.squared_distance_lp(s, P(1, 0)), Rational(1, 5))
        self.assertEqual(gr.squared_distance_sp(s, P(3, 1)), 1)
        self.assertEqual(gr.squared_distance_ss(s, gr.Segment(P(1, 0), P(1, -2))), Rational(1, 5))
        cut = gr.convex_cut([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], gr.Line(P(0, 0), P(2, 1)))
        self.assertEqual(gr.polygon_area(cut), Rational(3, 4))
        self.assertEqual(gr.polygon_centroid(cut), P(Rational(4, 9), Rational(11, 18)))
        for sign in (-1, 1):
            inf = Rational(sign, 0)
            with self.assertRaises(ValueError):
                P(inf, 0)
            with self.assertRaises(ValueError):
                gr.Circle(P(0, 0), inf)
            with self.assertRaises(ValueError):
                gr.Circle.from_squared_radius(P(0, 0), inf)

    def test_floating_predicate_regressions(self):
        P, S = gf.Point, gf.Segment
        p = P(1.5e-5, 0)
        for a, b in [(P(0, 0), P(1e-5, 0)), (P(1e-5, 0), P(0, 0))]:
            self.assertFalse(S(a, b).contains(p))
            self.assertAlmostEqual(gf.distance_ss(S(a, b), S(p, p)), 5e-6)
        poly = [P(0, -1), P(1, 0), P(1, 3e-10), P(0, 1)]
        self.assertEqual(gf.contains_point_in_polygon(poly, P(0.8, 1.5e-10)), 2)
        for size in (1e-200, 1e200):
            self.assertEqual(gf.projection(gf.Line(P(0, 0), P(size, 0)), P(1, 1)), P(1, 0))
        for scale in (1e-18, 1e-6, 1, 1e18):
            pts = [P(0, 0), P(scale, 0), P(scale / 2, scale)]
            self.assertEqual(gf.convex_hull(pts), [0, 1, 2])
            circle = gf.minimum_enclosing_circle(pts)
            self.assertAlmostEqual(circle.radius / scale, 0.625)
            self.assertTrue(all(circle.contains(p) for p in pts))

    def test_floating_circles_and_tools(self):
        P, C, L = gf.Point, gf.Circle, gf.Line
        n = 10**9
        u, v = P(n, n - 1), P(n - 1, n - 2)
        self.assertEqual(gf.segment_intersection(gf.Segment(-u, u), gf.Segment(-v, v)), P(0, 0))
        near = C(P(1e-18, 0), 1)
        self.assertEqual(gf.circle_relation(near, C(P(0, 0), 1)), 2)
        p, q = gf.circle_circle_cross_points(near, C(P(0, 0), 1))
        self.assertAlmostEqual(gf.distance_pp(p, q), 2)
        self.assertEqual(gf.circle_relation(C(P(1e18, 0), 1), C(P(0, 0), 1e18)), 2)
        big, small = C(P(0, 0), 1e9), C(P(1e9, 0), 1)
        for a, b in [(big, small), (small, big)]:
            self.assertEqual(gf.circle_circle_cross_points(a, b), (P(1e9, -1), P(1e9, 1)))
        unit = C(P(0, 0), 1)
        tangents = gf.common_tangent_points(unit, C(P(5e-11, 0), 1))
        self.assertEqual(tangents, [P(0, -1), P(0, 1)])
        line = L(P(-33, 31), P(23, -11))
        self.assertEqual(gf.circle_line_cross_points(C(P(0, 0), 5), line), (P(3, 4), P(3, 4)))
        self.assertEqual(gf.circle_segment_cross_points(unit, gf.Segment(P(0, 0), P(2, 0))), [P(1, 0)])
        self.assertEqual(gf.circle_segment_cross_points(unit, gf.Segment(P(1, 0), P(1, 0))), [P(1, 0)])
        self.assertEqual(gf.distance(L(P(0, 1), P(1, 1)), L(P(0, 3), P(1, 3))), 2)
        self.assertEqual(gf.distance(L(P(0, 1), P(1, 1)), gf.Segment(P(2, 2), P(3, 4))), 1)
        self.assertEqual(P(1, 0).rotate(math.pi / 2), P(0, 1))
        self.assertEqual(P(0, 3).normalized(), P(0, 1))
        self.assertEqual(gf.signed_angle(P(0, 1), P(1, 0)), -math.pi / 2)
        self.assertEqual(gf.angle(P(0, 1), P(1, 0)), math.pi / 2)
        points = [P(0, -1), P(0, 0), P(0, 1), P(-1, 0)]
        self.assertEqual(gf.argsort(points[::-1]), points)
        triangle = [P(0, 0), P(3, 0), P(0, 4)]
        self.assertEqual(gf.polygon_perimeter(triangle), 12)
        self.assertEqual(gf.polygon_centroid(triangle), P(1, 4 / 3))

    def test_minkowski_and_intersection(self):
        rng = Random(213)
        for _ in range(90):
            data = [
                [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(rng.randrange(10))] for _ in range(2)
            ]
            for g in (gi, gr, gf):
                polygons = []
                for raw in data:
                    pts = [g.Point(*p) for p in raw]
                    hull = [pts[i] for i in g.convex_hull(pts, True)]
                    if rng.randrange(2):
                        hull.reverse()
                    polygons.append(hull + hull[:1])
                a, b = polygons
                sums = [x + y for x in a for y in b]
                expected = [sums[i] for i in g.convex_hull(sums)]
                self.assertEqual(g.minkowski_sum(a, b), expected)
        for g in (gr, gf):
            P = g.Point
            square = [P(0, 0), P(2, 0), P(2, 2), P(0, 2)]
            for dx, dy, count, area in [(1, 1, 4, 1), (2, 1, 2, 0), (2, 2, 1, 0), (3, 3, 0, 0)]:
                shifted = [v + P(dx, dy) for v in square]
                for order in (shifted, shifted[::-1]):
                    result = g.convex_polygon_intersection(square, order)
                    self.assertEqual(len(result), count)
                    self.assertEqual(g.polygon_area(result), area)
