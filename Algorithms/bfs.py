from collections import deque
import time

from Base.grid import apply_move, copy_state, is_solved, legal_moves

def make_state_key(state):
    items = []
    for symbol in sorted(state):
        items.append((symbol, tuple(state[symbol])))
    return tuple(items)

def reconstruct_path(parents, goal_key):
    path = []
    current_key = goal_key
    while parents[current_key] is not None:
        previous_key, move = parents[current_key]
        path.append(move)
        current_key = previous_key
    path.reverse()
    return path

def make_result(start, final_state, solution, expanded_nodes, start_time):
    move_count = None
    if solution is not None:
        move_count = len(solution)
    return {
        "start_state": copy_state(start),
        "final_state": final_state,
        "solution": solution,
        "move_count": move_count,
        "expanded_nodes": expanded_nodes,
        "time_seconds": time.perf_counter() - start_time,
    }

def solve(start):
    start_time = time.perf_counter()
    if is_solved(start):
        return make_result(start, copy_state(start), [], 0, start_time)

    start_state = copy_state(start)
    start_key = make_state_key(start_state)
    # FIFO queue expands the shallowest frontier state first.
    queue = deque()
    queue.append((start_state, start_key))
    visited = {start_key}
    parents = {start_key: None}
    expanded_nodes = 0

    while queue:
        current_state, current_key = queue.popleft()
        expanded_nodes += 1
        for move in legal_moves(current_state):
            next_state = copy_state(current_state)
            if not apply_move(next_state, move):
                continue
            next_key = make_state_key(next_state)
            if next_key in visited:
                continue
            visited.add(next_key)
            parents[next_key] = (current_key, move)
            if is_solved(next_state):
                solution = reconstruct_path(parents, next_key)
                return make_result(start, next_state, solution, expanded_nodes, start_time)
            queue.append((next_state, next_key))

    return make_result(start, None, None, expanded_nodes, start_time)
