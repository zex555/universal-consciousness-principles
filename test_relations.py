import itertools as it
import unittest
from fractions import Fraction as F


def gaps(points, period):
    x = sorted(set(points))
    return max(b-a for a, b in zip(x, x[1:]+[x[0]+period]))


class Relations(unittest.TestCase):
    def test_circle(self):
        for directions, expected in [([0], 360), ([0, 180], 180),
                                     ([0, 90, 180], 180), ([0, 90, 180, 270], 90),
                                     ([0, 30, 180, 210], 150)]:
            self.assertEqual(gaps(directions, 360), expected)
        for n in range(1, 43):
            beta = gaps([F(i, n) for i in range(n)], 1)
            self.assertEqual(n*beta, 1)

    def test_circle_exhaustive_grid(self):
        # A cell is the arc from tick i up to the next tick.
        ticks = range(8)
        for n in range(1, 9):
            for p in it.combinations(ticks, n):
                for b in range(1, 9):
                    cells = {(i+k) % 8 for i in p for k in range(b)}
                    if len(cells) == 8:
                        break
                self.assertEqual(b, gaps(p, 8))
                self.assertGreaterEqual(n*b, 8)

    def test_cost_threshold(self):
        # One turn at the fixed speed costs 12 units.
        for n, c in it.product(range(1, 15), range(13)):
            def cost(m):
                return m*c + F(12, m)
            self.assertEqual(cost(n+1) < cost(n), c*n*(n+1) < 12)

    def test_shared_action(self):
        # Exhaust all binary observations and action sets on three states.
        choices = [set(), {0}, {1}, {0, 1}]
        checked = 0
        for p in it.product((0, 1), repeat=3):
            for f in it.product(choices, repeat=3):
                possible = any(all(rule[p[i]] in f[i] for i in range(3))
                               for rule in it.product((0, 1), repeat=2))
                criterion = all(set.intersection(*(f[i] for i in range(3) if p[i] == y))
                                for y in set(p))
                self.assertEqual(possible, criterion)
                checked += 1
        self.assertEqual(checked, 512)
