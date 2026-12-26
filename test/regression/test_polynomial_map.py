from itertools import product
from random import Random
import unittest

from cplib.datastructure import SegmentTree
from cplib.mathematics import (
    ExpansionLimit, LiftedMap, MatrixMod, PolynomialAction, PolynomialMap, PolynomialRange, StateOrbit,
)
from cplib.mathematics.polynomial import FormalPowerSeriesMod


class TestPolynomialMap(unittest.TestCase):
    def check(self, n, update, mod, starts, *, steps=10, **options):
        f = PolynomialMap(n, update, mod)
        plan = f.linearize(**options)
        self.assertIsInstance(plan, LiftedMap)
        self.assertIsInstance(plan.matrix, MatrixMod)
        self.assertEqual(plan.matrix.shape, (len(plan.basis),) * 2)
        for v in starts:
            v = list(v)
            w = [x % mod for x in v]
            total = [0]*n
            for k in range(steps+1):
                new = [x % mod for x in update(*w)]
                self.assertEqual(f(w), new)
                self.assertEqual(plan.matrix.matvec(plan.lift(w)), plan.lift(new))
                self.assertEqual(plan.pow_vec(k, v), w)
                self.assertEqual(plan.sum_vec(k, v), total)
                total = [(a+b) % mod for a, b in zip(total, w)]
                w = new
        return plan

    def test_squares(self):
        for m in (2, 6, 17, 998244353):
            p = self.check(2, lambda x, s: (x+1, s+x**2), m, [[1, 0], [-5, 7]])
            self.assertEqual(p.matrix.shape, (4, 4))
            k = 10**18
            self.assertEqual(p.pow_vec(k, [1, 0]), [(k+1)%m, (k*(k+1)*(2*k+1)//6)%m])

    def test_cubes(self):
        def update(a, b, s):
            return b, a+b, s+a**3
        p = self.check(3, update, 998244353, [[0, 1, 0], [3, -2, 7]])
        self.assertEqual(p.matrix.shape, (7, 7))
        self.assertEqual(p.pow_vec(10, [0, 1, 0]), [55, 89, 51436])

    def test_span(self):
        def update(x, y):
            return x+(x-y)**2, y+(x-y)**2
        with self.assertRaises(ExpansionLimit):
            PolynomialMap(2, update).linearize(max_degree=4)
        p = self.check(2, update, 998244353, [[5, 2], [0, 0], [-1, 3]], span=True)
        self.assertEqual(p.matrix.shape, (3, 3))
        self.assertEqual(p.pow_vec(10, [5, 2]), [95, 92])
        self.assertEqual(p.lift([5, 2]), [5, 2, 9])
        self.assertEqual(p.basis[2], {(2, 0): 1, (1, 1): 998244351, (0, 2): 1})
        with self.assertRaises(TypeError):
            p.basis[2][0, 2] = 0

    def test_small_fields(self):
        for m in (2, 3, 5):
            for span in (True, False):
                self.check(2, lambda x, y: (x*y+1, x**2+y**2+x), m, product(range(m), repeat=2),
                           reduce_powers=True, span=span, steps=5)
        small = PolynomialMap(1, lambda x: x**2+1, mod=5).linearize(reduce_powers=True)
        self.assertEqual(small.pow_vec(10**18, [0]), [1])
        # Positive exponents divisible by p-1 must still vanish at zero.
        self.check(1, lambda x: (x**1000,), 5, [[0], [1], [-1], [2]], reduce_powers=True)
        p = PolynomialMap(1, lambda x: x**5-x, 5).linearize(reduce_powers=True, max_degree=1)
        self.assertEqual(p.pow_vec(1, [3]), [0])

    def test_random_triangular(self):
        r = Random(197)
        for m in (2, 6, 101):
            for _ in range(12):
                a, b, c, d, e = [r.randrange(-9, 10) for _ in range(5)]

                def update(x, y, z):
                    return a*x+b, c*y+x**2, d*z+x*y+e*y**2-3*x**4

                starts = [[r.randrange(-10, 10) for _ in range(3)] for _ in range(2)]
                for span in ((False, True) if m != 6 else (False,)):
                    self.check(3, update, m, starts, span=span, steps=6)

    def test_common_basis_and_order(self):
        for span in (False, True):
            inc = PolynomialMap(2, lambda x, s: (x+1, s), 13)
            add = PolynomialMap(2, lambda x, s: (x, s+x**2), 13)
            a, b = PolynomialMap.linearize_many([inc, add], span=span)
            self.assertEqual(a.basis, b.basis)
            self.assertEqual(a.matrix.shape, (4, 4))
            tree = SegmentTree(2, MatrixMod.then, type(a.matrix).identity(4))
            tree.build([a.matrix, b.matrix])
            state = a.lift([2, 0])
            self.assertEqual(tree.prod(0, 2).matvec(state), b.lift([3, 9]))
            self.assertEqual(b.matrix.then(a.matrix).matvec(state), a.lift([3, 4]))
            tree.set(0, b.matrix)
            self.assertEqual(tree.all_prod().matvec(state), a.lift([2, 8]))

    def test_common_basis_mixed_updates(self):
        fs = [PolynomialMap(2, lambda x, y: (x*y+2, x**3), 3),
              PolynomialMap(2, lambda x, y: (y, x+2*y**2), 3)]
        for span in (False, True):
            plans = PolynomialMap.linearize_many(fs, reduce_powers=True, span=span)
            for start in product(range(3), repeat=2):
                state = start
                lifted = plans[0].lift(start)
                for i in (1, 0, 0, 1, 1, 0):
                    state = fs[i](state)
                    lifted = plans[i].matrix.matvec(lifted)
                    self.assertEqual(lifted, plans[0].lift(state))

    def test_callback_and_constants(self):
        calls = []
        def update(x, y):
            calls.append(1)
            return (x**0 + 3*(y-x) + x - y*3, 2-x)
        f = PolynomialMap(2, update, 6)
        self.assertEqual(f([2, 3]), [3, 0])
        p = f.linearize()
        self.assertEqual(p.pow_vec(2, [2, 3]), [1, 5])
        self.assertEqual(len(calls), 1)
        self.check(2, lambda x, y: (0, -1), 9, [[3, 4]])
        self.check(2, lambda x, y: (y, x), 8, [[3, 4]])
        self.check(2, lambda x, y: (x**2-x*x, y+6*x**20), 6, [[3, 4]], max_degree=1)
        self.assertEqual(PolynomialMap(1, lambda x: 9, 7)([0]), [2])

    def test_limits(self):
        f = PolynomialMap(1, lambda x: (x**2+1,))
        for span in (True, False):
            with self.assertRaises(ExpansionLimit):
                f.linearize(max_degree=8, span=span)
        self.assertEqual(f([3]), [10])
        with self.assertRaises(ExpansionLimit):
            f.linearize(max_dimension=1)
        with self.assertRaises(ExpansionLimit):
            PolynomialMap(2, lambda x, y: ((x+y)**6, y), max_terms=4)
        g = PolynomialMap(2, lambda x, s: (x+1, s+x**2), max_terms=2)
        with self.assertRaises(ExpansionLimit):
            g.linearize()
        for options in ({'max_dimension': 0}, {'max_degree': 0}):
            with self.assertRaises(ExpansionLimit):
                f.linearize(**options)

    def test_invalid_calls(self):
        for callback in (lambda x: 0 if x else 1, lambda x: x == 1, lambda x: x//2,
                         lambda x: x*0.5, lambda x: x**1.5):
            with self.assertRaises(TypeError):
                PolynomialMap(1, callback)
        for callback in (lambda x: x**-1, lambda x: (), lambda x: (x, x)):
            with self.assertRaises(ValueError):
                PolynomialMap(1, callback)
        for n, mod, limit in ((0, 2, 1), (1, 1, 1), (1, 3, 0)):
            with self.assertRaises(ValueError):
                PolynomialMap(n, lambda x: x, mod, max_terms=limit)
        f = PolynomialMap(1, lambda x: x, 6)
        for option in ('span', 'reduce_powers'):
            with self.assertRaises(ValueError):
                f.linearize(**{option: True})
        for maps in ([], [f, PolynomialMap(1, lambda x: x, 7)],
                     [f, PolynomialMap(2, lambda x, y: (x, y), 6)]):
            with self.assertRaises(ValueError):
                PolynomialMap.linearize_many(maps)
        p = f.linearize()
        for call in (lambda: f([]), lambda: p.lift([1, 2]), lambda: p.sum_vec(0, []),
                     lambda: p.pow_vec(0, []), lambda: p.sum_vec(-1, [0]), lambda: p.pow_vec(-1, [0])):
            with self.assertRaises(ValueError):
                call()

    def test_modulus_isolation(self):
        before = MatrixMod(0, 0).get_mod(), FormalPowerSeriesMod.get_mod()
        mod6 = PolynomialMap(1, lambda x: x+1, 6).linearize()
        mod7 = PolynomialMap(1, lambda x: x+1, 7).linearize(span=True)
        self.assertEqual(mod6.pow_vec(12, [3]), [3])
        self.assertEqual(mod7.pow_vec(12, [3]), [1])
        self.assertEqual((MatrixMod(0, 0).get_mod(), FormalPowerSeriesMod.get_mod()), before)


class TestPolynomialOutputs(unittest.TestCase):
    def test_only_requested_coordinates(self):
        f = PolynomialMap(2, lambda x, y: (x+1, y*y+1), 100)
        with self.assertRaises(ExpansionLimit):
            f.linearize(max_degree=2)
        plan = f.linearize(outputs=lambda x, y: (x*x, 2*x*x-3, x), outputs_only=True,
                           max_degree=2, max_dimension=3)
        self.assertEqual(len(plan.basis), 3)
        ks = [17, 0, 3, 1, 3, 100]
        for method in (plan.pow_vec, plan.sum_vec):
            with self.assertRaises(ValueError):
                method(0, [0, 0])
        v = [-4, 7]
        def out(k):
            a = k-4
            return [a*a%100, (2*a*a-3)%100, a%100]
        def total(k):
            return [sum(out(i)[j] for i in range(k))%100 for j in range(3)]
        self.assertEqual(plan.pow_outputs_many(iter(ks), v), list(map(out, ks)))
        self.assertEqual(plan.sum_outputs_many(iter(ks), v), list(map(total, ks)))
        self.assertEqual(plan.sum_outputs(17, v), total(17))
        self.assertEqual(plan.pow_outputs(17, v), out(17))
        self.assertEqual(plan.sum_outputs_many([], v), [])

    def test_default_projection(self):
        p = PolynomialMap(1, lambda x: x+2, 15).linearize()
        direct = LiftedMap(1, p.matrix, p.basis, p.lift)
        self.assertEqual(direct.pow_outputs(17, [4]), p.pow_vec(17, [4]))
        self.assertEqual(direct.sum_outputs(17, [4]), p.sum_vec(17, [4]))

    def test_dependent_outputs(self):
        f = PolynomialMap(2, lambda x, y: (x+y*y, y+y*y), 17)
        p = f.linearize(outputs=lambda x, y: (2*(x-y)**2, 5*(x-y)**2, 0),
                        outputs_only=True, span=True, max_dimension=1)
        self.assertEqual(len(p.basis), 1)
        self.assertEqual(p.pow_outputs(10**18, [3, 5]), [8, 3, 0])
        self.assertEqual(p.sum_outputs(4, [3, 5]), [15, 12, 0])
        g = PolynomialMap(1, lambda x: x+1, 5)
        p = g.linearize(outputs=lambda x: (x**5, x**5-x), reduce_powers=True, max_degree=1)
        self.assertEqual(p.pow_outputs(7, [-2]), [0, 0])
        self.assertEqual(p.pow_vec(8, [-2]), [1])
        self.assertEqual(p.pow_outputs(8, [-2]), [1, 0])

    def test_constants(self):
        f = PolynomialMap(1, lambda x: x*x+1, 9)
        for c, d in ((-2, 1), (0, 0)):
            p = f.linearize(outputs=lambda x: c, outputs_only=True, max_degree=0, max_dimension=d)
            self.assertEqual(len(p.basis), d)
            self.assertEqual(p.pow_outputs(123, [1]), [c%9])
            self.assertEqual(p.sum_outputs(123, [1]), [123*c%9])
        for opts in (dict(outputs_only=True), dict(outputs=lambda x: ())):
            with self.assertRaises(ValueError):
                f.linearize(**opts)
        with self.assertRaises(ExpansionLimit):
            f.linearize(outputs=lambda x: x**9, outputs_only=True)

    def test_shared_squares(self):
        class Local(MatrixMod):
            pass

        ks = [3, 1, 0, 10**10, 1, 0, 30]
        for mod in (1, 6, 101):
            Local.set_mod(mod)
            for n in (0, 1, 3):
                a = Local(n, n, [[i+2*j+1 for j in range(n)] for i in range(n)])
                v = [-1, 2, 9][:n]
                powers = a.pow_vec_many(iter(ks), v)
                self.assertEqual(powers, [a.pow_vec(k, v) for k in ks])
                self.assertIsNot(powers[2], powers[5])
                self.assertEqual(a.sum_vec_many(ks, v), [a.power_sum(k)[1].matvec(v) for k in ks])
        for method in (Local.pow_vec_many, Local.sum_vec_many):
            self.assertEqual(method(a, [], v), [])
            for matrix, lengths, vec in ((a, [-1], v), (a, [], []), (Local(1, 2), [1], [0, 1])):
                with self.assertRaises(ValueError):
                    method(matrix, lengths, vec)

    def test_weighted_paths(self):
        fs = [PolynomialMap(1, lambda x: 2*x+1, 15), PolynomialMap(1, lambda x: 3-x, 15)]
        plans = PolynomialMap.linearize_many(fs, outputs=lambda x: x**2)
        for weights in ([1, 1], [-2, 3], [0, 0]):
            p = LiftedMap.weighted_sum(plans, None if weights == [1, 1] else weights)
            paths = [(1, 4)]
            total = 0
            for k in range(6):
                self.assertEqual(p.pow_vec(k, [4]), [sum(w*x for w, x in paths)%15])
                squares = sum(w*x*x for w, x in paths)%15
                self.assertEqual(p.pow_outputs(k, [4]), [squares])
                self.assertEqual(p.sum_outputs(k, [4]), [total])
                total = (total+squares)%15
                paths = [(w*c, f([x])[0]) for w, x in paths for f, c in zip(fs, weights)]
        other = fs[0].linearize(outputs=lambda x: x**2)
        for args in (([],), (plans, [1]), ([plans[0], other],)):
            with self.assertRaises(ValueError):
                LiftedMap.weighted_sum(*args)


class TestPolynomialAction(unittest.TestCase):
    def test_parameter_monomials(self):
        for span in (True, False):
            f = PolynomialMap(2, lambda x, y, a, b: (a*x+b**3, y+(a*b+1)*x*x), 101,
                              parameters=2)
            action = f.compile_action(outputs=lambda x, y: (x*x, y, 2*y-x*x), max_degree=2, span=span)
            self.assertIsInstance(action, PolynomialAction)
            for params in ([0, 0], [3, -2], [102, 199]):
                p = action.bind(params)
                start = [7, 9]
                x, y = start
                for k in range(6):
                    self.assertEqual(p.pow_outputs(k, start), [x*x%101, y, (2*y-x*x)%101])
                    a, b = params
                    nxt = [(a*x+b**3)%101, (y+(a*b+1)*x*x)%101]
                    self.assertEqual(f([x, y], params), nxt)
                    self.assertEqual(action.apply_lifted(params, p.lift([x, y])), p.lift(nxt))
                    x, y = nxt
            branches = LiftedMap.weighted_sum([action.bind([1, 0]), action.bind([2, 0])])
            self.assertEqual(branches.pow_vec(1, [3, 4]), [9, 26])

    def test_small_field_parameters(self):
        f = PolynomialMap(1, lambda x, a: x**2+a**6*x, 5, parameters=1)
        for span in (False, True):
            action = f.compile_action(outputs=lambda x: x**7, outputs_only=True, span=span,
                                      reduce_powers=True, max_degree=4)
            for x, a in product(range(5), repeat=2):
                plan = action.bind([a])
                v = x
                for k in range(4):
                    self.assertEqual(plan.pow_outputs(k, [x]), [v**7%5])
                    v = (v*v+a**6*v)%5

    def test_lazy_affine(self):
        f = PolynomialMap(1, lambda x, m, b: m*x+b, 12, parameters=2)
        action = f.compile_action(outputs=lambda x: (x, x*x, 1))
        def compose(new, old):
            m, b = new
            a, c = old
            return m*a, m*c+b
        for fun in (None, compose):
            xs = [1, 2, 5, 9, -2, 8, -9]
            tree = action.segment_tree([[x] for x in xs], composition=fun)
            self.assertIsInstance(tree, PolynomialRange)
            for l, r, m, b in [(0, 7, 2, 3), (0, 7, 3, -1), (0, 4, 1, 4),
                               (1, 6, 0, -1), (2, 2, -1, -1), (1, 5, 4, 7)]:
                tree.range_apply(l, r, (m, b))
                xs[l:r] = [m*x+b for x in xs[l:r]]
            tree.set(3, [23])
            xs[3] = 23
            for l in range(8):
                for r in range(l, 8):
                    self.assertEqual(tree.prod(l, r),
                                     [sum(xs[l:r])%12, sum(x*x for x in xs[l:r])%12, r-l])
        self.assertEqual(action.segment_tree([]).prod(0, 0), [0, 0, 0])

    def test_range_products(self):
        rng = Random(357)
        mod = 998244353
        f = PolynomialMap(2, lambda a, b, x, y: (a+x, b+y), mod, parameters=2)
        action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
        self.assertEqual(len(action.basis), 4)
        def compose(new, old):
            return [x+y for x, y in zip(new, old)]
        values = [(x, 3-x) for x in range(23)]
        tree = action.segment_tree(values, composition=compose)
        for _ in range(250):
            l, r = sorted(rng.choices(range(24), k=2))
            dx, dy = (rng.randrange(-2*mod, 2*mod) for _ in range(2))
            tree.range_apply(l, r, [dx, dy])
            values[l:r] = [(x+dx, y+dy) for x, y in values[l:r]]
            l, r = sorted(rng.choices(range(24), k=2))
            self.assertEqual(tree.prod(l, r), [sum(x*y for x, y in values[l:r])%mod])

    def test_higher_degree_tags(self):
        f = PolynomialMap(1, lambda x, a: x+a, 101, parameters=1)
        for k in (0, 1, 2, 3, 17):
            action = f.compile_action(outputs=lambda x: x**k, outputs_only=True, max_degree=k)
            tree = action.segment_tree([[1], [2], [3], [4]], composition=lambda f, g: (f[0]+g[0],))
            tree.range_apply(0, 4, [-9])
            tree.range_apply(0, 4, [2])
            self.assertEqual(tree.prod(1, 3), [((-5)**k+(-4)**k)%101])

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            PolynomialMap(1, lambda x: x, parameters=-1)
        f = PolynomialMap(1, lambda x, k: x+k, parameters=1)
        action = f.compile_action()
        tree = action.segment_tree([[1]], composition=lambda f, g: (f[0]+g[0],))
        for call in (lambda: f([1]), lambda: f([], [2]), f.linearize, lambda: f.orbit([0]),
                     lambda: action.bind([]), lambda: action.apply_lifted([], [1, 1]),
                     lambda: action.apply_lifted([0], [0]), lambda: tree.range_apply(0, 1, [])):
            with self.assertRaises(ValueError):
                call()


class TestStateOrbit(unittest.TestCase):
    def test_tail_and_cycle(self):
        initial = [1, -1]
        orbit = StateOrbit(initial, lambda v: [min(v[0]+1, 3), -v[1]], max_states=4)
        initial[0] = 0
        self.assertEqual((orbit.start, orbit.period), (2, 2))
        orbit.state(0)[0] = 10
        for k in (0, 1, 2, 3, 4, 5, 10**20+1):
            self.assertEqual(orbit.state(k), [min(1+k, 3), (-1)**(k+1)])
            expected = [sum(range(1, min(k, 2)+1))+3*max(0, k-2), -(k%2)]
            self.assertEqual(orbit.sum_vec(k), expected)
            self.assertEqual(orbit.sum_vec(k, mod=7), [x%7 for x in expected])
        self.assertEqual(StateOrbit([], lambda v: v).sum_vec(123), [])

    def test_modular_orbit(self):
        orbit = PolynomialMap(1, lambda x: x*x, 1001).orbit([-999])
        self.assertEqual(orbit.state(0), [2])
        self.assertEqual(orbit.sum_vec(6), [1369])
        self.assertEqual(orbit.sum_vec(6, mod=1001), [368])
        self.assertEqual(orbit.sum_vec(6, mod=1), [0])
        with self.assertRaises(ExpansionLimit):
            StateOrbit([0], lambda v: [v[0]+1], max_states=4)
        for call in (lambda: orbit.state(-1), lambda: orbit.sum_vec(-1),
                     lambda: orbit.sum_vec(0, mod=0), lambda: StateOrbit([], lambda v: [1]),
                     lambda: StateOrbit([], lambda v: [], max_states=0)):
            with self.assertRaises(ValueError):
                call()


if __name__ == '__main__':
    unittest.main()
