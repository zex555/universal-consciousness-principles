"""Exact finite checks and counterexamples for AUDIT.md. Python 3.10+."""
import unittest
from itertools import product


class Principles(unittest.TestCase):
    def test_001(self):
        points = list(product(range(-1, 2), repeat=3))
        for p, q in product(points, repeat=2):
            self.assertEqual(p[:2] == q[:2],
                             (p[0]-q[0], p[1]-q[1]) == (0, 0))
        self.assertEqual({p[:2] for p in points if not any(p[:2])}, {(0, 0)})

    def test_002(self):
        vertices = {p for p in product(range(-1, 2), repeat=3)
                    if sum(x*x for x in p) == 1}

        def orbit(generators):
            reached = {(0, 0, 1)}
            while True:
                more = {g(*p) for g in generators for p in reached} - reached
                if not more:
                    return reached
                reached.update(more)

        rx = lambda x, y, z: (x, -z, y)
        rz = lambda x, y, z: (-y, x, z)
        for g in (rx, rz):
            self.assertEqual({g(*p) for p in vertices}, vertices)
        self.assertEqual(orbit([rx, rz]), vertices)
        self.assertEqual(len(orbit([rz])), 1)
        self.assertEqual({sum(x*y for x, y in zip(p, q))
                          for p, q in product(vertices, repeat=2) if p != q}, {-1, 0})

    def test_003(self):
        options = {'rest': (0, 7), 'a': (1, 8), 'b': (3, 10), 'c': (1, 8)}

        def solve(q):
            f = {x for x, (_, quality) in options.items() if quality >= q}
            if not f:
                return None
            lo = min(options[x][0] for x in f)
            hi = max(options[x][1] for x in f)
            return ({x for x in f if options[x][0] == lo},
                    {x for x in f if options[x][1] == hi}, 'rest' not in f)

        self.assertEqual(solve(8), ({'a', 'c'}, {'b'}, True))
        self.assertEqual(solve(7), ({'rest'}, {'b'}, False))
        self.assertIsNone(solve(11))

    def test_004(self):
        sets = [{i for i in range(3) if mask >> i & 1} for mask in range(8)]
        for costs in product((-1, 0, 1), repeat=3):
            def lower(a):
                return min((costs[i] for i in a), default=float('inf'))
            for a, b in product(sets, repeat=2):
                if a <= b:
                    self.assertLessEqual(lower(b), lower(a))
        self.assertGreater(min(3, 2), min([1]))

    def test_005(self):
        keys = ('red', 'blue')
        match = lambda door, available: door if door in available else None
        always = lambda door, available: 'red'
        self.assertEqual(match('red', keys), always('red', keys))
        self.assertNotEqual(match('blue', keys), always('blue', keys))
        self.assertIsNone(match('green', keys))
        self.assertEqual(match('blue', keys[::-1]), 'blue')

    def test_006(self):
        # The same computed outcomes support different goals.
        outcomes = {'rest': 0, 'left': -1, 'right': 1}
        def choose(target, available):
            return [a for a in available if outcomes[a] == target]
        self.assertEqual(choose(0, outcomes), ['rest'])
        self.assertEqual(choose(-1, outcomes), ['left'])
        self.assertEqual(choose(1, ['rest', 'left']), [])

    def test_007(self):
        psi = lambda x, y, z: x*x-y*y
        changed = lambda u, v, w: v*v-u*u
        for x, y, z in product(range(-2, 3), repeat=3):
            self.assertEqual(changed(y, x, z), psi(x, y, z))
        self.assertNotEqual(changed(1, 0, 0), psi(1, 0, 0))
        for a, c in product(range(4), repeat=2):
            loops = [int(i == a) + int(i != c) for i in range(4)]
            self.assertEqual(sum(loops), 4)
            self.assertEqual(sorted(loops), [1]*4 if a == c else [0, 1, 1, 2])

    def test_008(self):
        history = [('all angles equal', 'hypothesis')]
        def revise(event):
            if event not in history:
                history.append(event)
        for _ in range(2):
            revise(('all angles equal', 'refuted for octahedron'))
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0][1], 'hypothesis')
        self.assertEqual(history[-1][1], 'refuted for octahedron')

    def test_009(self):
        f = lambda x: x*(x-1)
        self.assertTrue(all(f(x) == 0 for x in (0, 1)))
        self.assertNotEqual(f(2), 0)

    def test_010(self):
        # State = (moves by player, points per win)
        base = ((1, 1), 1)
        fixed = lambda w: base
        bonus = lambda w: ((1 + (w == 0), 1 + (w == 1)), 1)
        reform = lambda w: ((1, 1), 2)
        self.assertEqual({fixed(w) for w in (0, 1)}, {base})
        self.assertNotEqual(bonus(0), bonus(1))
        self.assertEqual(reform(0), reform(1))
        self.assertNotEqual(reform(0), base)
