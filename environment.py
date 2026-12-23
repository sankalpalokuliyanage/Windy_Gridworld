"""Windy Gridworld with optional gusts, diagonal actions and stay."""
from random import Random

Position = tuple[int, int]


class WindyGridworld:
    rows, cols = 7, 10
    start = (3, 0)
    goal = (3, 7)
    wind = (0, 0, 0, 1, 1, 1, 2, 2, 1, 0)

    UP, DOWN, LEFT, RIGHT = range(4)
    MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))
    num_actions = len(MOVES)

    MODES = ("Calm", "Classic", "Gusts")
    EXTRA = ((-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0))
    SYMBOLS = "↑↓←→↖↗↙↘·"

    def __init__(self, mode="Classic", actions=4, seed=None):
        if mode not in self.MODES or actions not in (4, 8, 9):
            raise ValueError("Choose Calm, Classic or Gusts and 4, 8 or 9 actions")
        self.mode = mode
        self.rng = Random(seed)
        self.MOVES = (self.MOVES + self.EXTRA)[:actions]
        self.num_actions = actions
        if mode == "Calm":
            self.wind = (0,) * self.cols
        self.reset()

    def reset(self) -> Position:
        self.state = self.start
        self.steps = 0
        self.total_reward = 0
        self.last_wind = 0
        return self.state

    @property
    def done(self) -> bool:
        return self.state == self.goal

    def step(self, action: int) -> tuple[Position, int, bool]:
        """Apply the move and wind together, then clip to the board."""
        if self.done:
            raise RuntimeError("Goal reached. Call reset() before moving again.")
        if type(action) is not int or not 0 <= action < self.num_actions:
            raise ValueError("Choose UP, DOWN, LEFT or RIGHT (0 to 3).")

        self.last_wind = self.wind[self.state[1]]
        if self.mode == "Gusts" and self.last_wind:
            self.last_wind += self.rng.choice((-1, 0, 1))
        self.state = self.destination(self.state, action, self.last_wind)
        self.steps += 1
        reward = -1
        self.total_reward += reward
        return self.state, reward, self.done

    def destination(self, state, action, strength):
        row, col = state
        dr, dc = self.MOVES[action]
        return (max(0, min(self.rows - 1, row + dr - strength)),
                max(0, min(self.cols - 1, col + dc)))

    def render(self) -> str:
        marks = {self.start: "S", self.goal: "G"}
        marks[self.state] = "*" if self.done else "A"
        lines = [" Col   " + " ".join(map(str, range(self.cols)))]
        for r in range(self.rows):
            cells = [marks.get((r, c), ".") for c in range(self.cols)]
            lines.append(f"  {r}    " + " ".join(cells))
        lines.append(" Wind  " + " ".join(map(str, self.wind)))
        lines.append(f"Position {self.state}   Steps {self.steps}   Reward {self.total_reward}")
        return "\n".join(lines)


def play():
    env = WindyGridworld()
    keys = {"w": env.UP, "s": env.DOWN, "a": env.LEFT, "d": env.RIGHT}
    print("A = agent | S = start | G = goal | Wind = upward cells per move")
    while True:
        print("\n" + env.render())
        if env.done:
            print("Goal reached! Press R to replay or Q to quit.")
        try:
            key = input("W/A/S/D move | R reset | Q quit > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if key == "q":
            break
        if key == "r":
            env.reset()
        elif key in keys and not env.done:
            wind = env.wind[env.state[1]]
            env.step(keys[key])
            print(f"Applied upward wind: {wind}")


if __name__ == "__main__":
    play()
