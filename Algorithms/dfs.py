import time

from Base.grid import apply_move, copy_state, is_solved, legal_moves

def make_state_key(state):
    items = []
    for symbol in sorted(state):
        items.append((symbol, tuple(state[symbol])))
    return tuple(items)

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

def _depth_limited_dfs(start_state, start_key, limit, best_depth):
    stack = [(start_state, [], 0)]
    seen = {start_key}
    found_new = False
    expanded = 0
    while stack:
        state, path, depth = stack.pop()
        if limit is not None and depth == limit:
            continue
        expanded += 1
        for move in legal_moves(state):
            child = copy_state(state)
            if not apply_move(child, move):
                continue
            key = make_state_key(child)
            next_depth = depth + 1
            if key in seen:
                continue
            if best_depth is not None and key in best_depth and next_depth > best_depth[key]:
                continue
            if best_depth is not None and key not in best_depth:
                best_depth[key] = next_depth
                found_new = True
            if is_solved(child):
                return path + [move], child, True, expanded
            seen.add(key)
            stack.append((child, path + [move], next_depth))
    return None, None, found_new, expanded

def solve_dfs(start):
    start_time = time.perf_counter()
    if is_solved(start):
        return make_result(start, copy_state(start), [], 0, start_time)
    start_state = copy_state(start)
    solution, final_state, _, expanded = _depth_limited_dfs(
        start_state, make_state_key(start_state), None, None
    )
    return make_result(start, final_state, solution, expanded, start_time)

def solve_ids(start):
    start_time = time.perf_counter()
    if is_solved(start):
        return make_result(start, copy_state(start), [], 0, start_time)
    start_state = copy_state(start)
    start_key = make_state_key(start_state)
    best_depth = {start_key: 0}
    total_expanded = 0
    limit = 1
    while True:
        solution, final_state, found_new, expanded = _depth_limited_dfs(
            start_state, start_key, limit, best_depth
        )
        total_expanded += expanded
        if solution is not None or not found_new:
            return make_result(start, final_state, solution, total_expanded, start_time)
        limit += 1
