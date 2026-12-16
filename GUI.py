import queue
import threading
import tkinter as tk
from tkinter import ttk
from Algorithms.genetic import MAX_GEN, solve
from Base.grid import EXIT_ROW, SIZE, STEP, TARGET, VEHICLES, apply_move, copy_state, describe_move, exit_blockers, is_solved
from Base.randomizer import random_puzzle

CELL, FRAMES_PER_CELL, FRAME_MS, GAP_FRAMES = 52, 8, 22, 6
DARK_TEXT = {"C", "G"}


def attempt_text(board, moves):
    if not moves:
        return "Current Best Attempt: -"
    head = " -> ".join(describe_move(m) for m in moves[:2]) + (" -> ..." if len(moves) > 2 else "")
    if is_solved(board):
        return f"Current Best Attempt: {len(moves)} moves (reaches exit)\nFirst steps: {head}"
    b = exit_blockers(board)
    return f"Current Best Attempt: {len(moves)} moves | Target col {board[TARGET][1] + 1}, {b} blocker{'s' * (b != 1)} ahead\nFirst steps: {head}"


def draw_board(canvas, state, moving=None):
    canvas.delete("all")
    for r in range(SIZE):
        for c in range(SIZE):
            canvas.create_rectangle(c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL, outline="#cbd5e1", fill="#f8fafc")
    ex = SIZE * CELL
    canvas.create_line(ex, EXIT_ROW * CELL + 2, ex, (EXIT_ROW + 1) * CELL - 2, fill="#ef4444", width=4)
    canvas.create_text(ex + 23, EXIT_ROW * CELL + CELL // 2, text="EXIT", fill="#f87171", font=("Segoe UI", 9, "bold"))

    for vid, (r, c, n, orient) in state.items():
        w, h = (n * CELL, CELL) if orient == "H" else (CELL, n * CELL)
        dx, dy = moving[1:] if moving and moving[0] == vid else (0, 0)
        x1, y1 = c * CELL + 4 + dx, r * CELL + 4 + dy
        x2, y2 = x1 + w - 8, y1 + h - 8
        name, color = VEHICLES.get(vid, (vid, "#64748b"))
        label = "TARGET" if vid == TARGET else name.split()[0]
        active = moving and moving[0] == vid
        canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#facc15" if active else "#0f172a", width=3 if active else 2)
        canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label, fill="#0f172a" if vid in DARK_TEXT else "#fff", font=("Segoe UI", 8, "bold"))


def draw_chart(canvas, history):
    canvas.delete("all")
    w, h = int(canvas["width"]), int(canvas["height"])
    if len(history) < 2:
        canvas.create_text(w / 2, h / 2, text="Fitness curve will appear during evolution", fill="#64748b", font=("Segoe UI", 8))
        return
    lo, hi = min(history), max(history)
    span = (hi - lo) or 1.0
    pts = [v for i, y in enumerate(history) for v in (10 + (w - 20) * i / (len(history) - 1), h - 10 - (h - 20) * (y - lo) / span)]
    canvas.create_line(*pts, fill="#38bdf8", width=2)
    canvas.create_oval(pts[-2] - 3, pts[-1] - 3, pts[-2] + 3, pts[-1] + 3, fill="#10b981", outline="")


def build_gui():
    root = tk.Tk()
    root.title("Rush Hour — Genetic Algorithm")
    root.configure(bg="#0f172a")
    root.resizable(False, False)

    left = tk.Frame(root, bg="#0f172a")
    left.pack(side="left", padx=14, pady=14, anchor="n")
    tk.Label(left, text="Rush Hour Puzzle", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
    board_canvas = tk.Canvas(left, width=SIZE * CELL + 46, height=SIZE * CELL, bg="#0f172a", highlightthickness=0)
    board_canvas.pack()
    btns = tk.Frame(left, bg="#0f172a")
    btns.pack(fill="x", pady=(12, 0))

    right = tk.Frame(root, bg="#0f172a")
    right.pack(side="right", fill="both", expand=True, padx=(0, 14), pady=14)

    ga_box = tk.LabelFrame(right, text=" GA Progress (Current Best Attempt) ", bg="#1e293b", fg="#38bdf8", font=("Segoe UI", 9, "bold"), padx=10, pady=8)
    ga_box.pack(fill="x", pady=(0, 10))
    status_var, gen_var, fit_var, attempt_var = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
    tk.Label(ga_box, textvariable=status_var, bg="#1e293b", fg="#f8fafc", font=("Segoe UI", 9, "bold")).pack(anchor="w")
    row = tk.Frame(ga_box, bg="#1e293b")
    row.pack(fill="x", pady=4)
    tk.Label(row, textvariable=gen_var, bg="#1e293b", fg="#e2e8f0", font=("Segoe UI", 9)).pack(side="left")
    tk.Label(row, textvariable=fit_var, bg="#1e293b", fg="#a7f3d0", font=("Segoe UI", 9, "bold")).pack(side="right")
    progress = ttk.Progressbar(ga_box, maximum=MAX_GEN, mode="determinate")
    progress.pack(fill="x", pady=(0, 6))
    chart = tk.Canvas(ga_box, width=360, height=68, bg="#0f172a", highlightthickness=1, highlightbackground="#334155")
    chart.pack(fill="x", pady=(0, 6))
    tk.Label(ga_box, textvariable=attempt_var, bg="#1e293b", fg="#fde68a", font=("Segoe UI", 8), justify="left", wraplength=360).pack(anchor="w", pady=(0, 4))
    milestones = tk.Listbox(ga_box, height=4, bg="#0f172a", fg="#cbd5e1", relief="flat", font=("Consolas", 8), highlightthickness=0)
    milestones.pack(fill="x")

    sol_box = tk.LabelFrame(right, text=" Final Solution ", bg="#1e293b", fg="#10b981", font=("Segoe UI", 9, "bold"), padx=10, pady=8)
    sol_box.pack(fill="both", expand=True)
    sol_hdr = tk.StringVar()
    tk.Label(sol_box, textvariable=sol_hdr, bg="#1e293b", fg="#e2e8f0", font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 4))
    sol_wrap = tk.Frame(sol_box, bg="#1e293b")
    sol_wrap.pack(fill="both", expand=True)
    sb = tk.Scrollbar(sol_wrap)
    sb.pack(side="right", fill="y")
    sol_list = tk.Listbox(sol_wrap, width=44, height=8, bg="#0f172a", fg="#f8fafc", selectbackground="#0284c7", relief="flat", font=("Segoe UI", 9), highlightthickness=0, yscrollcommand=sb.set)
    sol_list.pack(side="left", fill="both", expand=True)
    sb.config(command=sol_list.yview)

    init = random_puzzle()
    events = queue.Queue()
    state = {"rid": 0, "board": init, "hist": [], "prev": None}
    anim = {"id": None, "moves": [], "board": copy_state(init), "idx": 0, "frame": 0, "gap": 0, "on": False}

    def stop_anim():
        if anim["id"] is not None:
            root.after_cancel(anim["id"])
        anim.update({"id": None, "on": False})

    def reset_view(board, status, sol_text="No final solution yet."):
        stop_anim()
        while not events.empty():
            events.get_nowait()
        state.update({"rid": state["rid"] + 1, "board": board, "hist": [], "prev": None})
        progress["value"] = 0
        status_var.set(status)
        gen_var.set(f"Generation: 0 / {MAX_GEN}")
        fit_var.set("Best Fitness: -")
        attempt_var.set("Current Best Attempt: -")
        sol_hdr.set(sol_text)
        milestones.delete(0, tk.END)
        sol_list.delete(0, tk.END)
        draw_chart(chart, [])
        draw_board(board_canvas, board)

    def step_anim():
        if not anim["on"]:
            return
        if anim["idx"] >= len(anim["moves"]):
            anim["on"] = False
            sol_list.selection_clear(0, tk.END)
            draw_board(board_canvas, anim["board"])
            status_var.set(f"Solution playback complete ({len(anim['moves'])} moves).")
            replay_btn.config(state="normal")
            return
        if anim["gap"] > 0:
            anim["gap"] -= 1
            anim["id"] = root.after(FRAME_MS, step_anim)
            return
        move = anim["moves"][anim["idx"]]
        vid, d, steps = move
        dr, dc = STEP[d]
        sol_list.selection_clear(0, tk.END)
        sol_list.selection_set(anim["idx"])
        sol_list.see(anim["idx"])
        if anim["frame"] < steps * FRAMES_PER_CELL:
            anim["frame"] += 1
            t = anim["frame"] / FRAMES_PER_CELL
            draw_board(board_canvas, anim["board"], (vid, dc * CELL * t, dr * CELL * t))
            status_var.set(f"Step {anim['idx'] + 1}/{len(anim['moves'])}: {describe_move(move)}")
        else:
            apply_move(anim["board"], move)
            draw_board(board_canvas, anim["board"])
            anim.update({"idx": anim["idx"] + 1, "frame": 0, "gap": GAP_FRAMES})
        anim["id"] = root.after(FRAME_MS, step_anim)

    def start_anim(moves):
        stop_anim()
        anim.update({"moves": list(moves), "board": copy_state(state["board"]), "idx": 0, "frame": 0, "gap": 4, "on": True})
        draw_board(board_canvas, anim["board"])
        replay_btn.config(state="disabled")
        step_anim()

    def poll():
        if not events.empty():
            kind, rid, *data = events.get_nowait()
            if rid == state["rid"]:
                if kind == "progress":
                    gen, fit, moves, board, improved = data
                    state["hist"].append(fit)
                    progress["value"] = gen
                    status_var.set("Evolving population...")
                    gen_var.set(f"Generation: {gen} / {MAX_GEN}")
                    fit_var.set(f"Best Fitness: {fit:.1f}")
                    attempt_var.set(attempt_text(board, moves))
                    draw_board(board_canvas, board)
                    draw_chart(chart, state["hist"])
                    if improved:
                        note = "initial" if state["prev"] is None else f"+{fit - state['prev']:.1f}"
                        state["prev"] = fit
                        milestones.insert(tk.END, f"Gen {gen:3d} | Fitness {fit:7.1f} ({note})")
                        milestones.see(tk.END)
                else:
                    found, gens, fit, moves, board = data
                    progress["value"] = MAX_GEN if found else gens
                    gen_var.set(f"Generation: {gens} / {MAX_GEN}")
                    fit_var.set(f"Best Fitness: {fit:.1f}")
                    attempt_var.set(attempt_text(board, moves))
                    for i, m in enumerate(moves, 1):
                        sol_list.insert(tk.END, f"{i}. {describe_move(m)}")
                    start_btn.config(state="normal")
                    if found:
                        sol_hdr.set(f"Solved in {len(moves)} moves (Generation {gens}):")
                        status_var.set(f"Solution found in {gens} generations!")
                        start_anim(moves)
                    else:
                        sol_hdr.set(f"Best partial attempt ({len(moves)} moves, unsolved):")
                        status_var.set("Reached max generations without a full solution.")
                        draw_board(board_canvas, board)
        root.after(25, poll)

    def start():
        reset_view(state["board"], "Evolving population...", "Waiting for final solution...")
        rid, board = state["rid"], copy_state(state["board"])
        start_btn.config(state="disabled")
        replay_btn.config(state="disabled")
        threading.Thread(
            target=lambda: events.put(("done", rid, *solve(board, lambda g, bf, m, b, imp: events.put(("progress", rid, g, bf, list(m), copy_state(b), imp))))),
            daemon=True,
        ).start()

    def reset():
        new_board = random_puzzle(exclude=state["board"])
        anim.update({"moves": [], "board": copy_state(new_board), "idx": 0, "frame": 0, "gap": 0})
        reset_view(new_board, "New board generated — click Start to solve.")
        start_btn.config(state="normal")
        replay_btn.config(state="disabled")

    start_btn = tk.Button(btns, text="Start", command=start, bg="#10b981", fg="white", relief="flat", width=10, pady=5, font=("Segoe UI", 9, "bold"))
    start_btn.pack(side="left", padx=(0, 6))
    replay_btn = tk.Button(btns, text="Replay", command=lambda: anim["moves"] and start_anim(anim["moves"]), bg="#3b82f6", fg="white", relief="flat", width=10, pady=5, font=("Segoe UI", 9, "bold"), state="disabled")
    replay_btn.pack(side="left", padx=(0, 6))
    tk.Button(btns, text="Reset", command=reset, bg="#475569", fg="white", relief="flat", width=10, pady=5, font=("Segoe UI", 9, "bold")).pack(side="left")

    reset_view(init, "Ready — click Start to solve this board.")
    root.after(25, poll)
    return root, state, start, replay_btn, reset


def main():
    root, *_ = build_gui()
    root.mainloop()


if __name__ == "__main__":
    main()
