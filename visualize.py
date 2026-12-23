"""Render the seed-7 classic policy and learning curves without dependencies."""
import csv
from main import LEARNERS, OUT
from environment import WindyGridworld
from training import train

MINT, GOLD, WHITE = "#68efd1", "#ffc477", "#f1f7ff"


def render():
    env = WindyGridworld()
    agent = LEARNERS["SARSA"](seed=7)
    train(env, agent)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 970 540">',
           '<rect width="970" height="540" rx="22" fill="#0b192d"/>']

    def text(x, y, value, color=WHITE, size=16, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'fill="{color}" font-family="DejaVu Sans,sans-serif">{value}</text>')

    text(30, 43, "WINDY GRIDWORLD    /    CLASSIC", MINT, 23)
    text(30, 80, "SARSA    ·    best action and estimated value")
    for col, wind in enumerate(env.wind):
        for row in range(env.rows):
            s = row, col
            x, y = 30+51*col, 102+51*row
            values = agent.values(s)
            best = max(values)
            level = max(0, min(1, 1+best/22))
            fill = f"rgb(26,{int(50+90*level)},119)" if s in agent.q else "#203049"
            edge = GOLD if s in (env.start, env.goal) else fill
            svg.append(f'<rect x="{x}" y="{y}" rx="6" width="47" height="47" '
                       f'fill="{fill}" stroke="{edge}" stroke-width="2"/>')
            if s in agent.q:
                text(x+23, y+22, env.SYMBOLS[values.index(best)], WHITE, 21, "middle")
                text(x+23, y+40, f"{best:.1f}", WHITE, 12, "middle")
            else:
                text(x+23, y+29, "G" if s == env.goal else "·", GOLD, 18, "middle")
        text(53+51*col, 483, wind, MINT, 17, "middle")
    text(30, 515, "Wind by column    /    gold borders mark start and goal", WHITE, 15)
    with (OUT/"training.csv").open() as f:
        data = list(csv.DictReader(f))
    scale = max(int(r["total_steps"]) for r in data)
    text(587, 80, "Goals completed during training")
    for count in range(0,501,100):
        y = 430-count*.6
        svg.append(f'<path d="M617 {y}h310" stroke="#354968"/>')
        text(607,y+5,count,WHITE,13,"end")
    for i,(name, color) in enumerate(zip(LEARNERS,(MINT,GOLD))):
        points = ["617,430"]
        for r in data:
            if r["agent"] == name:
                points.append(f'{617+310*int(r["total_steps"])/scale:.1f},{430-.6*int(r["goals"]):.1f}')
        svg.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"/>')
        text(621+i*150,506,name,color)
    text(616,458,"0",WHITE,14)
    text(927,458,f"{scale:,} steps",WHITE,14,"end")
    (OUT/"learning.svg").write_text("\n".join(svg+["</svg>"]),encoding="utf8")


if __name__ == "__main__":
    render()
