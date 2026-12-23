import unittest
from environment import WindyGridworld
from paths import shortest_path


class VariantTests(unittest.TestCase):
    def test_routes(self):
        for mode, n, length in [("Calm", 4, 7), ("Classic", 4, 15),
                                ("Classic", 8, 7), ("Classic", 9, 7)]:
            env = WindyGridworld(mode, n)
            self.assertEqual(len(shortest_path(env))-1, length)
            self.assertEqual(env.steps, 0)

    def test_stay_and_gusts(self):
        env = WindyGridworld("Gusts", 9, 7)
        with self.assertRaises(ValueError):
            shortest_path(env)
        self.assertEqual(env.step(8)[0], env.start)
        winds = set()
        for _ in range(100):
            env.state = (5, 6)
            env.step(8)
            winds.add(env.last_wind)
        self.assertEqual(winds, {1, 2, 3})
