SIZE = 6
EXIT_ROW = 2
TARGET = "X"
DIRS = {"H": ("L", "R"), "V": ("U", "D")}
STEP = {"L": (0, -1), "R": (0, 1), "U": (-1, 0), "D": (1, 0)}
DIR_NAMES = {"L": "left", "R": "right", "U": "up", "D": "down"}
TARGET_LENGTH = 2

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

def copy_state(state):
    new_state = {}
    for symbol, vehicle in state.items():
        new_state[symbol] = vehicle[:]
    return new_state

def make_grid(state):
    grid=[]
    for _ in range(SIZE):
        grid.append(["."] * SIZE)
    for symbol, (r, c, length, orient) in state.items():
        if orient == "H":
            dr, dc = (0, 1)
        else: 
            dr, dc=(1, 0)
        for i in range(length):
            grid[r + i * dr][c + i * dc] = symbol
    return grid

def max_steps(grid, v, d):
    if d not in DIRS[v[3]]:
        return 0
    if d == "L":
        r, c = v[0], v[1] - 1
        dr, dc = 0, -1
    elif d == "R":
        r, c = v[0], v[1] + v[2]
        dr, dc = 0, 1
    elif d == "U":
        r, c = v[0] - 1, v[1]
        dr, dc = -1, 0
    else:
        r, c = v[0] + v[2], v[1]
        dr, dc = 1, 0
    steps = 0
    while 0 <= r < SIZE and 0 <= c < SIZE and grid[r][c] == ".":
        steps += 1
        r += dr
        c += dc
    return steps

def legal_moves(state):
    grid = make_grid(state)
    moves = []

    for vid, vehicle in state.items():
        orientation = vehicle[3]
        directions = DIRS[orientation]

        for direction in directions:
            max_distance = max_steps(grid, vehicle, direction)

            for distance in range(1, max_distance + 1):
                move = (vid, direction, distance)
                moves.append(move)
    return moves

def apply_move(state, move):
    symbol, d, s = move
    if symbol not in state or s < 1 or s > max_steps(make_grid(state), state[symbol], d):
        return False
    dr, dc = STEP[d]
    state[symbol][0] += dr * s
    state[symbol][1] += dc * s
    return True

def is_solved(state):
    return state[TARGET][1] + state[TARGET][2] == SIZE

def exit_blockers(state):
    front = state[TARGET][1] + state[TARGET][2]
    grid = make_grid(state)
    exit_cells = grid[EXIT_ROW][front:]
    blockers = set()
    for cell in exit_cells:
        if cell != ".":
            blockers.add(cell)
    return len(blockers)

def describe_move(move):
    symbol, d, s = move
    name =VEHICLES[symbol][0]
    return f"Move {name} {DIR_NAMES[d]} {s} spaces"