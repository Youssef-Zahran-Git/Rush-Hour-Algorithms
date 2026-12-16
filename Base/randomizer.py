from collections import deque
import random
from Base.grid import EXIT_ROW, PUZZLE, SIZE, SPECS, TARGET, apply_move, copy_state, is_solved, legal_moves

MIN_LEN = 10
MAX_LEN = 28


def min_moves(start, limit=600):
    q = deque([(start, 0)])
    seen = {tuple(tuple(v) for v in start.values())}
    while q and len(seen) < limit:
        state, dist = q.popleft()
        if is_solved(state):
            return dist
        for m in legal_moves(state):
            nxt = copy_state(state)
            apply_move(nxt, m)
            key = tuple(tuple(v) for v in nxt.values())
            if key not in seen:
                seen.add(key)
                q.append((nxt, dist + 1))
    return None


def random_puzzle(min_depth=6, max_depth=11, exclude=None):
    rows = [r for r in range(SIZE) if r != EXIT_ROW]
    for _ in range(300):
        grid = [["."] * SIZE for _ in range(SIZE)]
        xc = random.randint(0, 1)
        state = {TARGET: [EXIT_ROW, xc, 2, "H"]}
        grid[EXIT_ROW][xc] = grid[EXIT_ROW][xc + 1] = TARGET
        order = random.sample(SPECS, len(SPECS))
        cols = random.sample(range(xc + 2, SIZE), 2)
        for i, (vid, n) in enumerate(order):
            for _ in range(30):
                orient = "V" if i < 2 else random.choice(("H", "V"))
                if i < 2:
                    r, c = random.randint(max(0, EXIT_ROW + 1 - n), min(EXIT_ROW, SIZE - n)), cols[i]
                elif orient == "H":
                    r, c = random.choice(rows), random.randint(0, SIZE - n)
                else:
                    r, c = random.randint(0, SIZE - n), random.randint(0, SIZE - 1)
                cells = [(r + k * (orient == "V"), c + k * (orient == "H")) for k in range(n)]
                if all(grid[rr][cc] == "." for rr, cc in cells):
                    for rr, cc in cells:
                        grid[rr][cc] = vid
                    state[vid] = [r, c, n, orient]
                    break
            else:
                break
        else:
            ordered = {k: state[k] for k in (TARGET, *(v for v, _ in SPECS))}
            if ordered != exclude and (d := min_moves(ordered)) is not None and min_depth <= d <= max_depth:
                return ordered
    return copy_state(PUZZLE)


def random_seq(start, length=None):
    n = random.randint(MIN_LEN, MAX_LEN) if length is None else length
    sim, seq, last = copy_state(start), [], None
    for _ in range(n):
        if is_solved(sim) or not (moves := legal_moves(sim)):
            break
        m = random.choice([x for x in moves if x[0] != last] or moves)
        apply_move(sim, m)
        seq.append(m)
        last = m[0]
    return seq
