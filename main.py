"""Run the full experiment suite from any directory."""
import csv
from pathlib import Path
from statistics import mean

from agents import RandomAgent, QLearningAgent, SarsaAgent
from environment import WindyGridworld
from paths import shortest_path
from training import train, evaluate

OUT = Path(__file__).parent / "results"
LEARNERS = {"SARSA": SarsaAgent, "Q-learning": QLearningAgent}


def write(filename, rows):
    with (OUT/filename).open("w", encoding="utf8", newline="") as f:
        table = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


def experiment(mode, n, name, seed, alpha=.5, decay=True):
    env = WindyGridworld(mode, n, seed+100)
    agent = LEARNERS[name](n, seed, alpha)
    history = train(env, agent, decay=decay)
    metrics = dict(mode=mode, actions=n, agent=name, seed=seed, alpha=alpha,
                   decay=decay, training_steps=history[-1]["total_steps"],
                   last50=mean(h["steps"] for h in history[-50:]),
                   **evaluate(env, agent))
    return metrics, history


def main():
    OUT.mkdir(exist_ok=True)
    rows, runs, curves, sweep = [], [], [], []
    for mode in WindyGridworld.MODES:
        for n in (4, 8, 9):
            env = WindyGridworld(mode, n)
            bfs = "" if mode == "Gusts" else len(shortest_path(env))-1
            for name in ("Random", *LEARNERS):
                if name == "Random":
                    batch = [evaluate(env, RandomAgent(n))]
                else:
                    batch = []
                    for seed in (7, 8, 9):
                        result, history = experiment(mode, n, name, seed)
                        runs.append(result)
                        batch.append(result)
                        if seed == 7 and mode == "Classic" and n == 4:
                            curves.extend(dict(agent=name, **h) for h in history)
                rows.append(dict(mode=mode, actions=n, agent=name, shortest=bfs,
                                 wins=sum(b["wins"] for b in batch),
                                 games=sum(b["games"] for b in batch),
                                 mean_steps=round(mean(b["mean_steps"] for b in batch), 2),
                                 training_steps="" if name=="Random" else
                                 round(mean(b["training_steps"] for b in batch), 1)))
    for name in LEARNERS:
        for alpha in (.1, .5, .9):
            for decay in (False, True):
                for seed in (7, 8, 9):
                    sweep.append(experiment("Classic", 4, name, seed, alpha, decay)[0])
    write("comparison.csv", rows)
    write("runs.csv", runs)
    write("training.csv", curves)
    write("sweep.csv", sweep)


if __name__ == "__main__":
    main()
