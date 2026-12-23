import unittest
from training import train, evaluate, WindyGridworld
from agents import SarsaAgent, QLearningAgent


class TrainingTests(unittest.TestCase):
    def test_budget_and_evaluation(self):
        for cls in (SarsaAgent, QLearningAgent):
            agent = cls(seed=7)
            env = WindyGridworld("Gusts", 4, 9)
            h = train(env, agent, 20, limit=5)
            self.assertEqual(h[-1]["total_steps"], 100)
            self.assertEqual(h[-1]["goals"], 0)
            self.assertEqual(h[-1]["epsilon"], .01)
            before = repr(agent.q), agent.rng.getstate()
            self.assertEqual(evaluate(env, agent, 3), evaluate(env, agent, 3))
            self.assertEqual(before, (repr(agent.q), agent.rng.getstate()))

    def test_sarsa_reuses_next_action(self):
        class Spy(SarsaAgent):
            calls = 0

            def choose(self, state, epsilon=0):
                self.calls += 1
                return 3

        agent = Spy()
        result = train(WindyGridworld("Calm"), agent, 1)
        self.assertEqual(agent.calls, 7)
        self.assertEqual(result[0]["reward"], -7)
        self.assertEqual(result[0]["goals"], 1)
