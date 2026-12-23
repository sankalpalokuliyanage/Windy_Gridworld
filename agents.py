"""Seeded policies for Windy Gridworld."""
from random import Random


class RandomAgent:
    def __init__(self, num_actions=4, seed=None):
        self.num_actions = num_actions
        self.rng = Random(seed)

    def choose(self, state):
        return self.rng.randrange(self.num_actions)


if __name__ == "__main__":
    from environment import WindyGridworld
    env = WindyGridworld()
    agent = RandomAgent(env.num_actions, seed=7)
    while not env.done and env.steps < 1000:
        env.step(agent.choose(env.state))
    print(env.render())
    print("Goal reached" if env.done else "Step limit reached")
