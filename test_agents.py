import unittest
from agents import RandomAgent


class AgentTests(unittest.TestCase):
    def test_seeded_walk(self):
        a, b = RandomAgent(seed=7), RandomAgent(seed=7)
        moves = [a.choose((3, 0)) for _ in range(100)]
        self.assertEqual(set(moves), set(range(4)))
        self.assertEqual(moves, [b.choose((3, 0)) for _ in range(100)])

    def test_on_and_off_policy(self):
        from agents import SarsaAgent, QLearningAgent
        for cls, expected in [(SarsaAgent, -13), (QLearningAgent, -4)]:
            a = cls(alpha=1)
            a.q[(0, 1)] = [-5, -8, -3, -12]
            self.assertEqual(a.choose((0, 1)), 2)
            a.update((0, 0), 3, -1, (0, 1), 3)
            self.assertEqual(a.values((0, 0))[3], expected)
            a.update((0, 0), 3, -1, (3, 7), None)
            self.assertEqual(a.values((0, 0))[3], -1)
