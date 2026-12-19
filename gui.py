"""Tkinter GUI that animates the jugs."""
import tkinter as tk
from tkinter import ttk, messagebox

from solver import ALGORITHMS, solve, validate

BG, INK, WATER, GLASS = "#eef4f6", "#12343b", "#2a9dc9", "#ffffff"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Water Jug Problem Solver")
        root.configure(bg=BG)
        self.caps, self.results, self.path = (4, 3), {}, []
        self.index, self.job, self.playing = 0, None, False

        top = tk.Frame(root, bg=BG)
        top.pack(pady=10)
        self.entries = []
        for label, value in [("Jug 1", 4), ("Jug 2", 3), ("Target", 2)]:
            tk.Label(top, text=label, bg=BG, fg=INK).pack(side="left", padx=4)
            entry = tk.Entry(top, width=5)
            entry.insert(0, value)
            entry.pack(side="left", padx=4)
            self.entries.append(entry)
        self.algo = ttk.Combobox(top, values=ALGORITHMS, state="readonly", width=6)
        self.algo.set("BFS")
        self.algo.pack(side="left", padx=8)
        self.algo.bind("<<ComboboxSelected>>", lambda e: self.show_algorithm())
        tk.Button(top, text="Solve", command=self.solve_all).pack(side="left")

        self.canvas = tk.Canvas(root, width=560, height=300, bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.info = tk.Label(root, bg=BG, fg=INK, font=("Segoe UI", 13, "bold"))
        self.info.pack()

        bar = tk.Frame(root, bg=BG)
        bar.pack(pady=6)
        for text, cmd in [("Back", self.back), ("Next", self.next),
                          ("Play / Pause", self.play), ("Restart", self.restart)]:
            tk.Button(bar, text=text, width=11, command=cmd).pack(side="left", padx=4)

        cols = ("Algorithm", "Steps", "Cost (L)", "Expanded", "Time (ms)")
        self.table = ttk.Treeview(root, columns=cols, show="headings", height=4)
        for c in cols:
            self.table.heading(c, text=c)
            self.table.column(c, width=110, anchor="center")
        self.table.pack(padx=12, pady=10)
        self.solve_all()

    def solve_all(self):
        try:
            caps, target = validate(*(e.get() for e in self.entries))
        except ValueError as error:
            messagebox.showwarning("Check your input", str(error))
            return
        self.caps = caps
        self.results = {n: solve(n, caps, target) for n in ALGORITHMS}
        self.table.delete(*self.table.get_children())
        for r in self.results.values():
            self.table.insert("", "end", values=(
                r["name"], r["steps"], r["cost"], r["expanded"], f'{r["time"]:.3f}'))
        self.show_algorithm()

    def show_algorithm(self):
        self.path = self.results[self.algo.get()]["path"]
        self.restart()

    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

    def restart(self):
        self.stop()
        self.playing, self.index = False, 0
        self.show_step()

    def show_step(self):
        action, state, cost = self.path[self.index]
        self.info.config(text=f"Step {self.index}/{len(self.path) - 1}: {action}"
                              f"   state = {state}   cost = {cost} L")
        self.draw(state)

    def draw(self, levels):
        c = self.canvas
        c.delete("all")
        biggest = max(self.caps)
        for i, (level, cap) in enumerate(zip(levels, self.caps)):
            x, bottom, width = 100 + i * 240, 260, 120
            height = 80 + 150 * cap / biggest
            water = height * level / cap
            c.create_rectangle(x, bottom - height, x + width, bottom, fill=GLASS, width=0)
            if water > 0:
                c.create_rectangle(x, bottom - water, x + width, bottom, fill=WATER, width=0)
            c.create_line(x, bottom - height, x, bottom, x + width, bottom,
                          x + width, bottom - height, fill=INK, width=4)
            c.create_text(x + width / 2, bottom + 22, fill=INK,
                          text=f"Jug {i + 1}: {round(level, 1):g} / {cap} L")

    def move(self, new_index):
        """Animate the water from the current step to new_index."""
        self.stop()
        old = self.path[self.index][1]
        self.index = new_index
        new = self.path[new_index][1]
        self.show_step()

        def frame(k):
            self.draw([o + (n - o) * k / 20 for o, n in zip(old, new)])
            if k < 20:
                self.job = self.root.after(30, frame, k + 1)
            elif self.playing:
                self.job = self.root.after(400, self.advance)
            else:
                self.job = None
        frame(0)

    def advance(self):
        if self.index < len(self.path) - 1:
            self.move(self.index + 1)
        else:
            self.playing = False

    def next(self):
        self.playing = False
        self.advance()

    def back(self):
        self.playing = False
        if self.index > 0:
            self.move(self.index - 1)

    def play(self):
        self.playing = not self.playing
        if self.playing:
            self.advance()


def run():
    root = tk.Tk()
    App(root)
    root.mainloop()
