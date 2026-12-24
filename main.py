import sys

from Algorithms import astar, bfs, dfs, greedy, genetic, ucs
from Base.grid import copy_state, make_grid
from Base.randomizer import random_puzzle
from gui import PRESET_PUZZLE, run_gui

ALGORITHMS = {
    "BFS": bfs.solve,
    "DFS": dfs.solve_dfs,
    "IDS": dfs.solve_ids,
    "UCS": ucs.solve,
    "Greedy": greedy.solve,
    "A*": astar.solve,
    "Genetic": genetic.solve,
}


def print_grid(state):
    for row in make_grid(state):
        print(" ".join(row))


def run_cli(use_random=False):
    puzzle = random_puzzle() if use_random else copy_state(PRESET_PUZZLE)
    print("Initial Board:")
    print_grid(puzzle)
    print("-" * 60)
    print(f"{'Algorithm':<10} {'Solved':<8} {'Moves':<7} {'Nodes / Gens':<18} {'Time (ms)':>10}")
    print("-" * 60)

    for name, solver in ALGORITHMS.items():
        result = solver(copy_state(puzzle))
        solved = result["solution"] is not None
        moves = str(result["move_count"]) if solved else "-"
        if result.get("expanded_nodes") is not None:
            info = str(result["expanded_nodes"])
        else:
            info = f"{result.get('generations')} gens ({result.get('fitness_evaluations')})"
        ms = f"{result['time_seconds'] * 1000:.2f}"
        print(f"{name:<10} {'Yes' if solved else 'No':<8} {moves:<7} {info:<18} {ms:>10}")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli(use_random="--random" in sys.argv)
    else:
        run_gui()
