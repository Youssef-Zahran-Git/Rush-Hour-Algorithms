import tkinter as tk
from Algorithms import astar, bfs, dfs, greedy, ucs, genetic
from Base.grid import EXIT_ROW, SIZE, TARGET, VEHICLES, apply_move, copy_state
from Base.randomizer import random_puzzle

ALGORITHMS = {
    "BFS": bfs.solve,
    "DFS": dfs.solve_dfs,
    "IDS": dfs.solve_ids,
    "UCS": ucs.solve,
    "Greedy": greedy.solve,
    "A*": astar.solve,
    "Genetic": genetic.solve,
}

PRESET = {
    "X": [2, 1, 2, "H"], "A": [0, 0, 2, "H"], "B": [0, 3, 3, "V"], "C": [1, 5, 3, "V"],
    "D": [3, 0, 3, "H"], "E": [4, 2, 2, "V"], "F": [5, 3, 2, "H"], "G": [0, 2, 2, "V"],
}

start = copy_state(PRESET)
states = [copy_state(start)]
CELL, after_id = 65, None

def nodes_text(res):
    if res.get("expanded_nodes") is not None:
        return str(res["expanded_nodes"])
    if res.get("generations") is not None:
        return f"{res['generations']} gens ({res.get('fitness_evaluations')})"
    return "-"

def draw(state=None):
    cur = state or states[-1]
    canvas.delete("all")
    for r in range(SIZE):
        for c in range(SIZE):
            canvas.create_rectangle(c*CELL, r*CELL, (c+1)*CELL, (r+1)*CELL,
                                    fill="#172554" if r == EXIT_ROW else "#1e293b", outline="#334155")
    for sym, (r, c, length, orient) in cur.items():
        _, color = VEHICLES.get(sym, (sym, "#64748b"))
        x2 = (c + (length if orient == "H" else 1)) * CELL - 4
        y2 = (r + (length if orient == "V" else 1)) * CELL - 4
        canvas.create_rectangle(c*CELL+4, r*CELL+4, x2, y2, fill=color,
                                outline="yellow" if sym == TARGET else "white")
        canvas.create_text((c*CELL+4+x2)/2, (r*CELL+4+y2)/2, text=sym, fill="white", font=("Arial", 12, "bold"))

def stop_play():
    global after_id
    if after_id:
        root.after_cancel(after_id)
        after_id = None

def play(i=0):
    global after_id
    draw(states[i])
    after_id = root.after(250, play, i + 1) if i + 1 < len(states) else None

def load(puzzle):
    global start, states
    stop_play()
    start, states = copy_state(puzzle), [copy_state(puzzle)]
    out.delete("1.0", "end")
    draw()

def run_algo(name):
    global states
    stop_play()
    res = ALGORITHMS[name](copy_state(start))
    ok = res["solution"] is not None
    line = f"{name}: {'Solved' if ok else 'Failed'} | moves={res['move_count'] if ok else '-'} | nodes={nodes_text(res)} | {res['time_seconds']*1000:.2f} ms\n"
    out.insert("end", line)
    if ok:
        cur = copy_state(start)
        states = [copy_state(cur)]
        for m in res["solution"]:
            apply_move(cur, m)
            states.append(copy_state(cur))
        play(0)

root = tk.Tk()
root.title("Rush Hour")

canvas = tk.Canvas(root, width=SIZE*CELL, height=SIZE*CELL, bg="#1e293b")
canvas.pack(side="left", padx=8, pady=8)

panel = tk.Frame(root)
panel.pack(side="left", fill="y", padx=8, pady=8)

algo_var = tk.StringVar(value="A*")
tk.OptionMenu(panel, algo_var, *ALGORITHMS).pack(fill="x", pady=4)
tk.Button(panel, text="Random", command=lambda: load(random_puzzle())).pack(fill="x")
tk.Button(panel, text="Solve", command=lambda: run_algo(algo_var.get())).pack(fill="x")

out = tk.Text(panel, width=48, height=12)
out.pack(pady=6)

draw()
root.mainloop()
