# Windy Gridworld

**What happens when moving down sends you up?** In column 6, a downward step adds one row and the wind subtracts two. The robot ends up one square higher. Learn a route with SARSA or Q-learning, then change the wind and see where the policy breaks.

![Classic SARSA action values, policy arrows and cumulative goals during training](results/learning.svg)

[Interactive lab](#play-the-grid) · [Results](#what-the-agents-learned) · [Reproduce](#reproduce-the-experiments)

## Play the grid

Use Python 3.11 with Tkinter. All code uses the standard library. Run from this folder.

```bash
python simulator.py
```

The four selectors control wind, action count, agent and training seed. Start with **Classic / 4 / SARSA / 7**. The model trains locally for 500 episodes when selected. Press **Start** to play, **Pause** to freeze and **Step** to move once. **Reset** replays the same evaluation seed. **Train** repeats training with the selected seed.

- **Policy** shows a highest-valued move and its estimate on visited cells. Brighter cells have higher estimates. Arrows use the first maximizing action for display. Players break ties randomly.
- **BFS** overlays a shortest route in gold for Calm and Classic. The mint trail shows recent actual moves. Under Gusts, a single deterministic route cannot represent all outcomes.
- The small chart below the grid shows mean steps per block of 25 training episodes. The side panel shows the last chosen action and actual wind strength.
- **Manual** uses W/A/S/D for up/left/down/right. With 8 or 9 actions add Q/E/Z/C for northwest/northeast/southwest/southeast. Space selects stay with 9 actions. Wind still applies when staying.

Without Tkinter, use `python environment.py` for keyboard play or `python agents.py` for a seeded random walk.

## Why pass the goal?

The start is (3, 0) and the goal is (3, 7). Coordinates are zero-based. Each action costs one point, including the final move and any move blocked by the boundary.

```text
Column    0 1 2 3 4 5 6 7 8 9
Wind      0 0 0 1 1 1 2 2 1 0
```

Use the wind in the **departure column**. Add the action, subtract wind from the row, then clamp both coordinates to the 7 × 10 board. Try nine moves right, four down and two left. This 15-step route descends in the calm last column, then uses the wind in column 8 to land on the goal.

Calm sets every strength to zero. Gusts adds −1, 0 or +1 with equal probability on each step from a windy column. The [environment](environment.py) samples wind separately from the agent's exploration decisions.

## What the agents learned

Each learner trained for 500 episodes per seed (7, 8, 9). Each resulting policy played 50 evaluation games with exploration off. Random played 50 games per configuration. Timeouts count as 1,000 steps in the averages.

| Wind | Actions | BFS | Random mean | SARSA mean | Q-learning mean |
|---|---:|---:|---:|---:|---:|
| Classic | 4 | 15 | 925.26 | 15.67 | 15.00 |
| Classic | 8 | 7 | 890.18 | 7.00 | 7.00 |
| Classic | 9 | 7 | 924.42 | 7.00 | 7.00 |
| Gusts | 4 | — | 930.58 | 349.36 | 23.64 |
| Gusts | 8 | — | 835.06 | 17.51 | 345.97 |
| Gusts | 9 | — | 781.92 | 341.47 | 16.23 |

**Why is 349.36 so high?** With four actions and gusts, SARSA seeds 7 and 8 averaged 22.88 and 25.20 steps. Seed 9 timed out in all 50 tests. Select **Gusts / 4 / SARSA / 9**, enable Policy and press Start. In this replay the agent reaches (0, 9) and keeps choosing UP against the boundary. During training, exploration can get it unstuck. Greedy evaluation exposes the loop.

The 150 evaluations share just three trained policies per configuration. A single bad seed can dominate the mean. See [individual runs](results/runs.csv) for success counts, standard deviations and training effort, and [all nine configurations](results/comparison.csv) for the calm baseline too.

### The learning rule

Both [agents](agents.py) start with zero values. SARSA uses the next action it actually selected, including exploratory moves. Q-learning uses the highest next estimate. The [training loop](training.py) carries the selected move into the next step.

```python
target = reward if done else reward + gamma * next_value
estimate += alpha * (target - estimate)
```

With next values of −5, −8, −3 and −12, choosing the last action gives SARSA a target of −13. Q-learning uses −4. Both use γ = 1. Reaching the goal ends the return. At the time limit we still estimate future reward because the goal has not been reached.

### Does exploration decay help?

The default learning rate is 0.5 and exploration falls linearly from 10% to 1%. The [parameter sweep](results/sweep.csv) tests rates 0.1, 0.5 and 0.9 with fixed 10% exploration or decay. At 0.5 on the classic four-action grid, SARSA with fixed exploration reached the goal in 50 of 150 greedy tests. With decay it reached 150 of 150. Q-learning reached 150 of 150 under both schedules.

## Reproduce the experiments

```bash
python -m unittest -v
python main.py
python visualize.py
```

The scripts replace the CSV files and chart in `results/`. [Training history](results/training.csv) covers both classic four-action learners at seed 7. The chart counts goals against cumulative steps, so a timeout adds steps without adding a goal. [Breadth-first search](paths.py) supplies the deterministic benchmark independently of learning.
