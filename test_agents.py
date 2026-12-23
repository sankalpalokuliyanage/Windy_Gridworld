import unittest
from agents import RandomAgent


class AgentTests(unittest.TestCase):
    def test_seeded_walk(self):
        a, b = RandomAgent(seed=7), RandomAgent(seed=7)
        moves = [a.choose((3, 0)) for _ in range(100)]
        self.assertEqual(set(moves), set(range(4)))
        self.assertEqual(moves, [b.choose((3, 0)) for _ in range(100)])
