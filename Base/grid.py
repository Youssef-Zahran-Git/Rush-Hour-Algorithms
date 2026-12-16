SIZE = 6
EXIT_ROW = 2
TARGET = "X"
DIRS = {"H": ("L", "R"), "V": ("U", "D")}
STEP = {"L": (0, -1), "R": (0, 1), "U": (-1, 0), "D": (1, 0)}
DIR_NAMES = {"L": "left", "R": "right", "U": "up", "D": "down"}

VEHICLES = {
    "X": ("Red Target Car", "#ef4444"),
    "A": ("Blue Car", "#2563eb"),
    "B": ("Green Truck", "#16a34a"),
    "C": ("Yellow Truck", "#eab308"),
    "D": ("Orange Truck", "#f97316"),
    "E": ("Purple Car", "#7c3aed"),
    "F": ("Pink Car", "#ec4899"),
    "G": ("Cyan Truck", "#06b6d4"),
}
SPECS = (("A", 2), ("B", 3), ("C", 3), ("D", 3), ("E", 2), ("F", 2), ("G", 3))
PUZZLE = {
    "X": [2, 1, 2, "H"], "A": [0, 0, 2, "H"], "B": [0, 5, 3, "V"], "C": [1, 0, 3, "V"],
    "D": [1, 3, 3, "V"], "E": [4, 0, 2, "V"], "F": [4, 4, 2, "H"], "G": [5, 2, 3, "H"],
}

def make_grid(state):
    grid = [["."] * SIZE for _ in range(SIZE)]
    for vid, (r, c, length, orient) in state.items():
        dr, dc = (0, 1) if orient == "H" else (1, 0)
        for i in range(length):
            grid[r + i * dr][c + i * dc] = vid
    return grid


def max_steps(grid, v, d):
    if d not in DIRS[v[3]]:
        return 0
    dr, dc = STEP[d]
    off = 1 if d in ("L", "U") else v[2]
    r, c, steps = v[0] + dr * off, v[1] + dc * off, 0
    while 0 <= r < SIZE and 0 <= c < SIZE and grid[r][c] == ".":
        steps, r, c = steps + 1, r + dr, c + dc
    return steps


def legal_moves(state):
    grid = make_grid(state)
    return [(vid, d, s) for vid, v in state.items() for d in DIRS[v[3]] for s in range(1, max_steps(grid, v, d) + 1)]


def apply_move(state, move):
    vid, d, s = move
    if vid not in state or s < 1 or s > max_steps(make_grid(state), state[vid], d):
        return False
    dr, dc = STEP[d]
    state[vid][0] += dr * s
    state[vid][1] += dc * s
    return True


def is_solved(state):
    return state[TARGET][0] == EXIT_ROW and state[TARGET][1] + state[TARGET][2] == SIZE


def exit_blockers(state):
    front = state[TARGET][1] + state[TARGET][2]
    return len({c for c in make_grid(state)[EXIT_ROW][front:] if c != "."})


def describe_move(move):
    vid, d, s = move
    name = VEHICLES.get(vid, (f"Vehicle {vid}", "#64748b"))[0]
    return f"Move {name} {DIR_NAMES[d]} {s} space{'s' * (s != 1)}"
