import unittest

from environment import WindyGridworld


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.env = WindyGridworld()

    def test_wind_uses_departure_column(self):
        env = self.env
        for expected in [(3, 1), (3, 2), (3, 3), (2, 4)]:
            self.assertEqual(env.step(env.RIGHT), (expected, -1, False))

    def test_wind_can_cancel_or_reverse_down(self):
        env = self.env
        env.state = (3, 3)
        self.assertEqual(env.step(env.DOWN), ((3, 3), -1, False))
        env.state = (4, 6)
        self.assertEqual(env.step(env.DOWN), ((3, 6), -1, False))
        self.assertEqual(env.step(env.RIGHT), ((1, 7), -1, False))

    def test_boundaries(self):
        env = self.env
        for pos, move in [((0, 6), env.UP), ((6, 0), env.DOWN),
                          ((3, 0), env.LEFT), ((4, 9), env.RIGHT)]:
            env.state = pos
            self.assertEqual(env.step(move), (pos, -1, False))
        env.state = (6, 3)
        self.assertEqual(env.step(env.DOWN)[0], (6, 3))

    def test_invalid_actions(self):
        env = self.env
        for action in (-1, 4, True, 1.5, "up", None):
            with self.assertRaises(ValueError):
                env.step(action)
        self.assertEqual((env.state, env.steps, env.total_reward), ((3, 0), 0, 0))

    def test_goal_and_reset(self):
        env = self.env
        for move in [env.RIGHT]*9 + [env.DOWN]*4 + [env.LEFT]:
            self.assertFalse(env.step(move)[2])
        self.assertEqual(env.step(env.LEFT), ((3, 7), -1, True))
        self.assertEqual((env.steps, env.total_reward), (15, -15))
        with self.assertRaises(RuntimeError):
            env.step(env.UP)
        self.assertEqual(env.reset(), (3, 0))
        self.assertFalse(env.done)
        self.assertEqual((env.steps, env.total_reward), (0, 0))


if __name__ == "__main__":
    unittest.main()
