"""Breadth-first shortest routes for known deterministic transitions."""
from collections import deque


def shortest_path(env):
    if env.mode == "Gusts":
        raise ValueError("No single deterministic shortest path under gusts")
    frontier = deque([[env.start]])
    seen = {env.start}
    while frontier:
        path = frontier.popleft()
        state = path[-1]
        if state == env.goal:
            return path
        for a in range(env.num_actions):
            new = env.destination(state, a, env.wind[state[1]])
            if new not in seen:
                frontier.append(path + [new])
                seen.add(new)
    raise ValueError("Goal unreachable")
