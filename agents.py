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


class SarsaAgent(RandomAgent):
    def __init__(self, num_actions=4, seed=None, alpha=.5, gamma=1.0):
        super().__init__(num_actions, seed)
        if not 0 < alpha <= 1 or not 0 <= gamma <= 1:
            raise ValueError("Invalid alpha or gamma")
        self.alpha, self.gamma = alpha, gamma
        self.q = {}

    def values(self, state):
        return self.q.get(state, [0.0] * self.num_actions)

    def choose(self, state, epsilon=0.0):
        if not 0 <= epsilon <= 1:
            raise ValueError("Invalid exploration probability")
        if epsilon and self.rng.random() < epsilon:
            return super().choose(state)
        row = self.values(state)
        best = max(row)
        return self.rng.choice([i for i, v in enumerate(row) if v == best])

    def future(self, state, action):
        return self.values(state)[action]

    def update(self, state, action, reward, new, next_action):
        # None means the goal was reached. Time limits still bootstrap.
        target = reward
        if next_action is not None:
            target += self.gamma * self.future(new, next_action)
        row = self.q.setdefault(state, [0.0] * self.num_actions)
        row[action] += self.alpha * (target - row[action])


class QLearningAgent(SarsaAgent):
    def future(self, state, action):
        return max(self.values(state))
