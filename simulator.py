"""Keyboard navigation, seeded policy playback and training in Tkinter."""
import tkinter as tk
from tkinter import ttk

from agents import RandomAgent
from main import LEARNERS, WindyGridworld, train, shortest_path

BG, MINT, GOLD, INK = "#0b192d", "#68efd1", "#ffc477", "#ecf6ff"


class Simulator:
    def __init__(self, root):
        self.root = root
        root.title("Windy Gridworld   /   Policy lab")
        bar = ttk.Frame(root, padding=10)
        bar.pack(fill="x")
        self.timer = None
        self.running = False
        self.offset = 0

        def menu(options, default, width):
            box = ttk.Combobox(bar, state="readonly", values=options, width=width)
            box.set(default)
            box.pack(side="left", padx=4)
            box.bind("<<ComboboxSelected>>", self.configure)
            return box

        self.mode = menu(WindyGridworld.MODES, "Classic", 9)
        self.moves = menu((4, 8, 9), 4, 3)
        self.name = menu(("Manual", "Random", *LEARNERS), "SARSA", 12)
        self.seed = menu((7, 8, 9), 7, 3)
        self.play = ttk.Button(bar, text="Start", command=self.toggle)
        self.play.pack(side="left", padx=3)
        for label, fn in [("Step", self.single), ("Reset", self.reset), ("Train", self.configure)]:
            ttk.Button(bar, text=label, command=fn, width=7).pack(side="left", padx=2)
        self.policy = tk.BooleanVar()
        self.bfs = tk.BooleanVar()
        for title, option in [("Policy", self.policy), ("BFS", self.bfs)]:
            ttk.Checkbutton(bar, text=title, variable=option).pack(side="left")
        self.c = tk.Canvas(root, width=800, height=606, bg=BG, highlightthickness=0)
        self.c.pack()
        root.bind("<KeyPress>", self.key)
        self.configure()
        self.animate()

    def configure(self, event=None):
        self.pause()
        self.kind = self.name.get()
        self.n = int(self.moves.get())
        seed = int(self.seed.get())
        world = WindyGridworld(self.mode.get(), self.n, seed+100)
        self.path = shortest_path(world) if world.mode != "Gusts" else []
        self.history = []
        self.agent = RandomAgent(self.n, 1234)
        if self.kind in LEARNERS:
            self.agent = LEARNERS[self.kind](self.n, seed)
            self.history = train(world, self.agent)
        self.reset()

    def pause(self):
        self.running = False
        self.play.configure(text="Start")
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def reset(self):
        self.pause()
        self.env = WindyGridworld(self.mode.get(), self.n, 10000)
        self.agent.rng.seed(1234)
        self.trail = [self.env.start]
        self.last = None
        self.progress = 1
        self.c.focus_set()
        self.draw()

    def key(self, event):
        keys = ("w","s","a","d","q","e","z","c","space")
        key = event.keysym.lower()
        if self.kind == "Manual" and key in keys and keys.index(key) < self.n:
            self.move(keys.index(key))
            return "break"

    def move(self, action):
        if self.env.done or self.env.steps >= 1000:
            return
        self.env.step(action)
        self.last = action
        self.trail.append(self.env.state)
        self.progress = 0
        if self.env.done or self.env.steps >= 1000:
            self.pause()

    def single(self):
        self.pause()
        if self.kind != "Manual":
            self.move(self.agent.choose(self.env.state))

    def toggle(self):
        if self.running:
            self.pause()
        elif self.kind != "Manual":
            if self.env.done or self.env.steps >= 1000:
                self.reset()
            self.running = True
            self.play.configure(text="Pause")
            self.advance()

    def advance(self):
        self.timer = None
        self.move(self.agent.choose(self.env.state))
        if self.running:
            self.timer = self.root.after(280, self.advance)

    def animate(self):
        self.offset = (self.offset+2) % 32
        self.progress = min(1, self.progress+.2)
        self.draw()
        self.root.after(45, self.animate)

    @staticmethod
    def center(state):
        r, col = state
        return 64+64*col, 116+64*r

    def draw(self):
        c, env = self.c, self.env
        c.delete("all")

        def label(x, y, text, size=12, color=INK, anchor="center"):
            c.create_text(x,y,text=text,font=("Segoe UI",size,"bold"),fill=color,anchor=anchor)

        label(32,32,"WINDY GRIDWORLD",19,MINT,"w")
        ref = f"BFS  {len(self.path)-1} steps" if self.path else "Gusts   /   variable paths"
        label(765,32,ref,13,GOLD,"e")
        show = self.policy.get() and self.history
        for col, wind in enumerate(env.wind):
            label(64+64*col,67,f"↑ {wind}" if wind else "0",11,MINT)
            for r in range(env.rows):
                state = r, col
                x,y = self.center(state)
                fill = ("#1b2f48","#204265","#245984")[wind]
                arrow = ""
                if show and state in self.agent.q:
                    row = self.agent.values(state)
                    value = max(row)
                    fill = "#184060" if value < -25 else f"#18{int(140+3*value):02x}71"
                    arrow = env.SYMBOLS[row.index(value)]
                c.create_rectangle(x-30,y-30,x+30,y+30,fill=fill,outline="")
                if wind:
                    v = y+16-(self.offset*wind)%32
                    c.create_line(x-21,v+7,x-21,v-6,arrow="last",fill="#6595bc")
                if state in (env.start,env.goal):
                    label(x,y,"S" if state==env.start else "G",18,GOLD)
                elif arrow:
                    label(x,y-8,arrow,16)
                    label(x,y+15,f"{value:.1f}",9)
        if self.bfs.get() and self.path:
            c.create_line(*map(self.center,self.path),fill=GOLD,dash=(5,5),width=3)
        if len(self.trail)>1:
            c.create_line(*map(self.center,self.trail[-60:]),fill=MINT,width=3)
        x,y = self.center(env.state)
        if len(self.trail)>1:
            ox,oy = self.center(self.trail[-2])
            x,y = ox+(x-ox)*self.progress,oy+(y-oy)*self.progress
        c.create_oval(x-15,y-15,x+15,y+15,fill=GOLD,outline=BG,width=2)
        for dx in (-6,6):
            c.create_oval(x+dx-2,y-4,x+dx+2,y+3,fill=BG)
        for i,(key,v) in enumerate([("STEPS",env.steps),("REWARD",env.total_reward),
                                    ("ACTION","–" if self.last is None else env.SYMBOLS[self.last]),
                                    ("WIND",env.last_wind)]):
            label(735,110+81*i,key,10,MINT)
            label(735,140+81*i,v,17)
        status = "Goal!" if env.done else "Limit" if env.steps>=1000 else str(env.state)
        label(735,470,status,13,GOLD)
        if self.history:
            label(32,568,"500 episodes   /   steps per 25-episode block",11,INK,"w")
            series = [sum(h["steps"] for h in self.history[i:i+25])/25 for i in range(0,500,25)]
            c.create_line(*[(420+17*i,595-50*v/max(series)) for i,v in enumerate(series)],fill=MINT,width=2)
        else:
            label(400,567,"Manual   /   WASD move     Q E Z C diagonals (8+)     Space stay (9)")
        if self.kind == "Manual":
            self.play.configure(state="disabled")
        else:
            self.play.configure(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    Simulator(root)
    root.mainloop()
