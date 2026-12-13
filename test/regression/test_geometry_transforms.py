import math
import unittest
from random import Random

from cplib.geometry import floating as gf, integer as gi, rational as gr
from cplib.mathematics.rational import Rational


class GeometryTransformsTest(unittest.TestCase):
    def test_affine(self):
        rng = Random(142)
        for g in (gi, gr, gf):
            A, P = g.AffineTransform, g.Point
            p = P(2, -3)
            self.assertEqual(A()(p), p)
            self.assertEqual(A.rotation90(-1)(p), P(-3, -2))
            self.assertEqual(A.scaling(3)(p), P(6, -9))
            reflection = A.translation(10, 0) @ A.scaling(-1, 1)
            self.assertEqual(reflection(p), P(8, -3))
            self.assertEqual(reflection.apply_vector(p), P(-2, -3))
            with self.assertRaises(ValueError):
                A(1, 2, 2, 4).inverse()
            for _ in range(200):
                a, b, c, d, tx, ty = (rng.randrange(-20, 21) for _ in range(6))
                f = A(a, b, c, d, tx, ty)
                h = A.translation(-ty, tx) @ A.rotation90(a)
                self.assertEqual((f @ h)(p), f(h(p)))
                self.assertEqual(f(p), P(2 * a - 3 * b + tx, 2 * c - 3 * d + ty))
                self.assertEqual(f.determinant(), a * d - b * c)
                if f.determinant():
                    q = f.inverse()(f(p))
                    if g is gf:
                        self.assertAlmostEqual(q.x, p.x)
                        self.assertAlmostEqual(q.y, p.y)
                    else:
                        self.assertEqual((q.x, q.y), (p.x, p.y))
        self.assertEqual(gi.AffineTransform.scaling(3).inverse()(gi.Point(1, 0)).x, Rational(1, 3))
        r = gr.AffineTransform.scaling(Rational(2, 3))
        self.assertEqual(r.inverse()(gr.Point(1, 0)).x, Rational(3, 2))
        self.assertEqual(gf.AffineTransform.rotation(math.pi / 2)(gf.Point(1, 0)), gf.Point(0, 1))

        n = 10**9
        close = gf.AffineTransform(n, n - 1, n - 1, n - 2)
        self.assertEqual(close.determinant(), -1)
        self.assertEqual(close.inverse().a, 2 - n)

    def test_lines(self):
        rng = Random(478)
        for _ in range(250):
            points = [
                gr.Point(rng.randrange(-6, 7), rng.randrange(-6, 7)) for _ in range(rng.randrange(1, 18))
            ]
            poly = [points[i] for i in gr.convex_hull(points)]
            k = rng.randrange(len(poly))
            poly = poly[k:] + poly[:k]
            if rng.randrange(2):
                poly.reverse()
            axes = [(poly[-1], poly[0]), (poly[0], gr.Point(11, 8))]
            axes += [
                (
                    gr.Point(rng.randrange(-8, 9), rng.randrange(-8, 9)),
                    gr.Point(rng.randrange(-8, 9), rng.randrange(-8, 9)),
                )
                for _ in range(4)
            ]
            for g in (gi, gr, gf):

                def convert(p):
                    return g.Point(int(p.x), int(p.y))

                index = g.ConvexPolygon([convert(p) for p in poly])
                for a, b in axes:
                    if a == b:
                        continue
                    expected = []
                    for i, q in enumerate(poly):
                        p = poly[i - 1]
                        if not gr.orient(a, b, q):
                            expected.append(q)
                        if gr.orient(a, b, p) * gr.orient(a, b, q) < 0:
                            expected.append(gr.cross_point(gr.Line(a, b), gr.Line(p, q)))
                    expected = sorted(set(expected), reverse=b < a)
                    if g is gf:
                        expected = [gf.Point(float(p.x), float(p.y)) for p in expected]
                    self.assertEqual(index.line_intersection(g.Line(convert(a), convert(b))), expected)
        P = gf.Point
        index = gf.ConvexPolygon([P(0, 0), P(1, 0), P(1, 1e-18), P(0, 1e-18)])
        xs = index.line_intersection(gf.Line(P(0, -1e-18), P(1, 2e-18)))
        self.assertEqual(len(xs), 2)
        self.assertAlmostEqual(xs[0].x, 1 / 3)
        self.assertAlmostEqual(xs[1].x, 2 / 3)
        with self.assertRaises(ValueError):
            index.line_intersection(gf.Line(P(0, 0), P(0, 0)))

    def test_intersection(self):
        rng = Random(7543)
        P = gr.Point
        for _ in range(500):
            polygons = []
            for _ in range(2):
                raw = [P(rng.randrange(-5, 6), rng.randrange(-5, 6)) for _ in range(rng.randrange(0, 13))]
                poly = [raw[i] for i in gr.convex_hull(raw, keep_collinear=True)]
                if poly:
                    k = rng.randrange(len(poly))
                    poly = poly[k:] + poly[:k]
                    if rng.randrange(2):
                        poly.reverse()
                    if rng.randrange(2):
                        poly += poly[:1]
                polygons.append(poly)
            a, b = polygons
            # Independent reference using every edge pair and point containment.
            candidates = [p for p in a if gr.contains_point_in_polygon(b, p)]
            candidates.extend(p for p in b if gr.contains_point_in_polygon(a, p))
            for i, p in enumerate(a):
                for j, q in enumerate(b):
                    hit = gr.segment_intersection(gr.Segment(a[i - 1], p), gr.Segment(b[j - 1], q))
                    if isinstance(hit, P):
                        candidates.append(hit)
                    elif hit is not None:
                        candidates.extend((hit.start, hit.end))
            expected = [candidates[i] for i in gr.convex_hull(candidates)]
            if gr.polygon_signed_area(a) < 0:
                expected[1:] = expected[:0:-1]
            self.assertEqual(gr.convex_polygon_intersection(a, b), expected, (a, b))

            def as_float(vs):
                return [gf.Point(float(p.x), float(p.y)) for p in vs]

            self.assertEqual(gf.convex_polygon_intersection(as_float(a), as_float(b)), as_float(expected))
        box = [P(0, 0), P(2, 0), P(2, 2), P(0, 2)]
        self.assertEqual(gr.convex_polygon_intersection(box, box), box)
        self.assertEqual(gr.convex_polygon_intersection(box, [P(1, -1), P(1, 3)]), [P(1, 0), P(1, 2)])
        self.assertEqual(
            gr.convex_polygon_intersection([P(0, 0), P(3, 2)], [P(1, 0), P(1, 2)]), [P(1, Rational(2, 3))]
        )
        for k in (1e-18, 1e18):
            square = [gf.Point(float(p.x) * k, float(p.y) * k) for p in box]
            shifted = [p + gf.Point(k, k) for p in square]
            clipped = gf.convex_polygon_intersection(square, shifted)
            self.assertEqual(len(clipped), 4)
            self.assertAlmostEqual(gf.polygon_area(clipped) / (k * k), 1)
