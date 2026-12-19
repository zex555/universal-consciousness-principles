import unittest
from itertools import product


def observe(left, right, sign):
    physical_count = len(left | right)
    value = len(left) + sign * len(right)
    return physical_count, value


class Matches(unittest.TestCase):
    def test_switch_only(self):
        for a, b in product(range(5), repeat=2):
            left, right = set(range(a)), set(range(a, a+b))
            before, plus = observe(left, right, 1)
            after, minus = observe(left, right, -1)
            self.assertEqual(before, after)
            self.assertEqual(before, plus)
            self.assertEqual(after-minus, 2*b)
            self.assertEqual(after == minus, b == 0)
            self.assertEqual(minus == 0, a == b)

    def test_same_sum_different_predictions(self):
        x, y = ({1, 2, 3}, {4}), ({1, 2}, {3, 4})
        self.assertEqual(observe(*x, 1), observe(*y, 1))
        self.assertEqual(observe(*x, -1), (4, 2))
        self.assertEqual(observe(*y, -1), (4, 0))

    def test_removal_changes_count(self):
        left, right = {1, 2, 3}, {4}
        self.assertEqual(observe(left, right, -1), (4, 2))
        right.remove(4)
        self.assertEqual(observe(left, right, -1), (3, 3))
