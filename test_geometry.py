"""UP-002. Exact arithmetic unless a test explicitly says numerical."""
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from math import cos, sin, pi, sqrt


def poly(u):
    return 7*(u**3-u)**2-1


def isolate(steps):
    lo, hi = F(1), F(6, 5)
    for _ in range(steps):
        mid = (lo+hi)/2
        if poly(mid) < 0:
            lo = mid
        else:
            hi = mid
    return lo, hi


# a + b*phi as an integer pair, phi**2 = 1 + phi
def squared_distance(p, q):
    c = d = 0
    for (a, b), (x, y) in zip(p, q):
        m, n = a-x, b-y
        c += m*m+n*n
        d += 2*m*n+n*n
    return c, d


class Geometry(unittest.TestCase):
    def test_golden_ratio(self):
        zero = (0, 0)
        sq = lambda p: squared_distance([p], [zero])
        # r=1, R=phi+1, L=phi
        self.assertEqual(sq((0, 1)), (1, 1))
        self.assertNotEqual(sq((1, 0)), (2, 0))  # r=1, R=2

    def test_seventh_roots(self):
        # C_i = z**i + z**(-i). Verify the closure polynomial in q.
        for q in range(-3, 4):
            c = [2, q]
            for _ in range(2):
                c.append(q*c[-1]-c[-2])
            x = 2-q
            self.assertEqual(1+sum(c[1:]), -(x**3-7*x*x+14*x-7))
        for step in (1, 2, 3):
            self.assertEqual({step*i % 7 for i in range(7)}, set(range(7)))
            self.assertEqual(step*7 % 7, 0)

    def test_U_interval(self):
        a, b = isolate(80)
        self.assertLess(poly(a), 0)
        self.assertGreater(poly(b), 0)
        self.assertEqual(b-a, F(1, 5*2**80))
        self.assertTrue(F('1.15238243548124') < a < b < F('1.15238243548125'))

    def test_chords_numerical(self):
        for k in (1, 2, 3):
            u = 1/(2*sin(k*pi/7))
            self.assertAlmostEqual(u**3-u, (1 if k == 1 else -1)/sqrt(7))
            self.assertAlmostEqual(poly(u), 0)
        self.assertAlmostEqual(sin(2*pi/7)/sin(pi/7), 2*cos(pi/7))

    def test_scale_and_transfer_numerical(self):
        phi = (1+sqrt(5))/2
        u = float(isolate(70)[0])
        for e in (1, 13, 18):
            for n in (6, 7, 8):
                r = (phi-1)*e/(2*sin(pi/n))
                outer = phi*e/(2*sin(pi/n))
                side = outer-r
                self.assertAlmostEqual(side**2, r*outer)
                self.assertEqual(abs(side/e-u) < 1e-12, n == 7)
            r6 = e*2*sin(pi/7)*sin(2*pi/5)/sin(pi/5)
            self.assertAlmostEqual(r6/e, phi/u)
            self.assertAlmostEqual(r6/e, 1.404077274116, places=11)

    def test_all_dodecahedron_corners(self):
        zero = ((0, 0),)*3
        points = set(product(((1, 0), (-1, 0)), repeat=3))
        for i, j in product((-1, 1), repeat=2):
            p = ((0, 0), (-i, i), (0, j))
            points.update(p[k:]+p[:k] for k in range(3))
        self.assertEqual(len(points), 20)
        # 4/phi**2 = 8-4*phi
        edge = (8, -4)
        count = 0
        for b in points:
            self.assertEqual(squared_distance(b, zero), (3, 0))
            neighbors = []
            for a in points - {b}:
                x, y = squared_distance(a, b)
                # Exact lower bound from 1.61 < phi < 1.62 for other distances.
                if (x, y) == edge:
                    neighbors.append(a)
                else:
                    self.assertGreater(100*(x-8)+min(161*(y+4), 162*(y+4)), 0)
            self.assertEqual(len(neighbors), 3)
            for a, c in combinations(neighbors, 2):
                self.assertEqual(squared_distance(a, c), (4, 0))
                count += 1
        self.assertEqual(count, 60)
