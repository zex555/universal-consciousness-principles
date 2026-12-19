import unittest
from itertools import combinations


def step(state, action, items):
    if action == '+' and state.isdisjoint(items):
        return state | items
    if action == '-' and items <= state:
        return state - items
    raise ValueError('invalid transition')


class Sequence(unittest.TestCase):
    def test_same_start_two_continuations(self):
        start = {'A'}
        self.assertEqual(step(start, '+', {'B'}), {'A', 'B'})
        self.assertEqual(step(start, '-', {'A'}), set())
        self.assertEqual(start, {'A'})

    def test_order_matters(self):
        one = step(set(), '+', {'A'})
        self.assertEqual(step(one, '-', {'A'}), set())
        with self.assertRaises(ValueError):
            step(set(), '-', {'A'})

    def test_equal_counts_distinct_states(self):
        start = {'A'}
        two = step(start, '+', {'B'})
        end = step(two, '-', {'A'})
        self.assertEqual(len(start), len(end))
        self.assertNotEqual(start, end)
        self.assertEqual(step(two, '-', {'B'}), start)

    def test_all_transitions_on_four_objects(self):
        sets = [set(c) for i in range(5) for c in combinations('ABCD', i)]
        for state in sets:
            for items in sets:
                for op, undo, sign in [('+', '-', 1), ('-', '+', -1)]:
                    valid = not (state & items) if op == '+' else not (items - state)
                    if valid:
                        end = step(state, op, items)
                        self.assertEqual(len(end), len(state) + sign*len(items))
                        self.assertEqual(step(end, undo, items), state)
                    else:
                        with self.assertRaises(ValueError):
                            step(state, op, items)
