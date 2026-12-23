"""Bounded episodes. Training and evaluation use separate random streams."""
from copy import copy
from random import Random
from statistics import mean, pstdev

from environment import WindyGridworld


def train(env, agent, episodes=500, decay=True, limit=1000):
    if min(episodes, limit) < 1:
        raise ValueError("Use positive episode and step budgets")
    history = []
    total = successes = 0
    for i in range(episodes):
        epsilon = .1 - .09*i/max(1, episodes-1) if decay else .1
        state = env.reset()
        action = agent.choose(state, epsilon)
        while not env.done and env.steps < limit:
            new, reward, done = env.step(action)
            following = None if done else agent.choose(new, epsilon)
            agent.update(state, action, reward, new, following)
            state, action = new, following
        total += env.steps
        successes += env.done
        history.append(dict(episode=i+1, epsilon=round(epsilon, 6), steps=env.steps,
                            reward=env.total_reward, success=int(env.done),
                            total_steps=total, goals=successes))
    return history


def evaluate(env, agent, games=50, limit=1000):
    policy = copy(agent)
    policy.rng = Random(1234)
    lengths, wins = [], 0
    for i in range(games):
        game = WindyGridworld(env.mode, env.num_actions, 10000+i)
        while not game.done and game.steps < limit:
            game.step(policy.choose(game.state))
        lengths.append(game.steps)
        wins += game.done
    return dict(wins=wins, games=games, mean_steps=round(mean(lengths), 2),
                sd_steps=round(pstdev(lengths), 2), mean_reward=-round(mean(lengths), 2))
