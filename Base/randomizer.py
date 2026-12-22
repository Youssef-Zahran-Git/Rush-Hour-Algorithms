import random
from Base.grid import (EXIT_ROW,SIZE,SPECS,TARGET,TARGET_LENGTH,make_grid,)

def random_puzzle():
    while True:
        target_col = random.randrange(SIZE - TARGET_LENGTH + 1)
        state = {
            TARGET: [EXIT_ROW, target_col, TARGET_LENGTH, "H"]
        }
        grid = make_grid(state)
        all_placed = True

        for symbol, length in SPECS:
            placed = False

            for _ in range(50):
                orientation = random.choice(("H", "V"))

                if orientation == "H":
                    row = random.randrange(SIZE)
                    col = random.randrange(SIZE - length + 1)
                    cells = [(row, col + i) for i in range(length)]
                else:
                    row = random.randrange(SIZE - length + 1)
                    col = random.randrange(SIZE)
                    cells = [(row + i, col) for i in range(length)]

                free = True

                for r, c in cells:
                    if grid[r][c] != ".":
                        free = False
                        break

                if free:
                    state[symbol] = [row, col, length, orientation]

                    for r, c in cells:
                        grid[r][c] = symbol

                    placed = True
                    break

            if not placed:
                all_placed = False
                break

        if all_placed:
            return state