import heapq
import time

from Base.grid import apply_move, copy_state, exit_blockers, is_solved, legal_moves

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

def heuristic(state):
    return exit_blockers(state)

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
    # Priority queue ordered by f(n) = g(n) + h(n), with unit move cost 1.
    counter = 0
    frontier = []
    heapq.heappush(frontier, (heuristic(start_state), 0, counter, start_state, start_key))
    best_g = {start_key: 0}
    parents = {start_key: None}
    expanded_nodes = 0

    while frontier:
        _, g_cost, _, current_state, current_key = heapq.heappop(frontier)
        if g_cost > best_g[current_key]:
            continue
        if is_solved(current_state):
            solution = reconstruct_path(parents, current_key)
            return make_result(start, current_state, solution, expanded_nodes, start_time)
        expanded_nodes += 1
        for move in legal_moves(current_state):
            next_state = copy_state(current_state)
            if not apply_move(next_state, move):
                continue
            next_g = g_cost + 1
            next_key = make_state_key(next_state)
            if next_key not in best_g or next_g < best_g[next_key]:
                best_g[next_key] = next_g
                parents[next_key] = (current_key, move)
                counter += 1
                heapq.heappush(frontier, (next_g + heuristic(next_state), next_g, counter, next_state, next_key))

    return make_result(start, None, None, expanded_nodes, start_time)
