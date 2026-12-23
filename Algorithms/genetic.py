import random
import time

from Base.grid import TARGET, apply_move, copy_state, exit_blockers, is_solved, legal_moves

POP_SIZE = 60
MAX_GEN = 150
MAX_LEN = 20
ELITE_SIZE = 2
CROSS_RATE = 0.8
MUT_RATE = 0.35


def random_sequence(start):
    board = copy_state(start)
    sequence = []
    for _ in range(random.randint(1, MAX_LEN)):
        options = legal_moves(board)
        if not options:
            break
        move = random.choice(options)
        apply_move(board, move)
        sequence.append(move)
    return sequence


def evaluate(start, sequence):
    board = copy_state(start)
    executed = []
    invalid = 0
    for move in sequence:
        if apply_move(board, move):
            executed.append(move)
            if is_solved(board):
                return 10000 - len(executed) * 10 - invalid * 20, executed, True, board
        else:
            invalid += 1
    score = max(1, 200 + board[TARGET][1] * 30 - exit_blockers(board) * 25 - invalid * 15)
    return score, executed, False, None


def select_parent(scored, total_weight):
    # Roulette-wheel selection weighted by positive fitness scores.
    pick = random.uniform(0, total_weight)
    running = 0
    for score, _, sequence, _, _, _ in scored:
        running += score
        if running >= pick:
            return sequence[:]
    return scored[-1][2][:]


def make_child(start, parent1, parent2):
    child = parent1[:MAX_LEN]
    if random.random() <= CROSS_RATE and min(len(parent1), len(parent2)) >= 2:
        cut = random.randint(1, min(len(parent1), len(parent2)) - 1)
        child = (parent1[:cut] + parent2[cut:])[:MAX_LEN]
    if random.random() <= MUT_RATE and child:
        board = copy_state(start)
        pivot = random.randrange(len(child))
        for index in range(len(child)):
            options = legal_moves(board)
            if not options:
                return child[:index]
            if index == pivot or child[index] not in options:
                child[index] = random.choice(options)
            apply_move(board, child[index])
    return child


def make_result(start, final_state, solution, start_time, fitness_evaluations, generations):
    move_count = None
    if solution is not None:
        move_count = len(solution)
    return {
        "start_state": copy_state(start),
        "final_state": final_state,
        "solution": solution,
        "move_count": move_count,
        "expanded_nodes": None,
        "time_seconds": time.perf_counter() - start_time,
        "fitness_evaluations": fitness_evaluations,
        "generations": generations,
    }


def solve(start):
    start_time = time.perf_counter()
    if is_solved(start):
        return make_result(start, copy_state(start), [], start_time, 0, 0)
    population = []
    for _ in range(POP_SIZE):
        population.append(random_sequence(start))

    fitness_evaluations = 0
    generations = 0
    for _ in range(MAX_GEN):
        generations += 1
        scored = []
        total_weight = 0
        for index in range(len(population)):
            sequence = population[index]
            score, executed, solved, final_board = evaluate(start, sequence)
            fitness_evaluations += 1
            scored.append((score, index, sequence, executed, solved, final_board))
            total_weight += score
        scored.sort(reverse=True)
        if scored[0][4]:
            return make_result(start, scored[0][5], scored[0][3], start_time, fitness_evaluations, generations)

        next_population = []
        for item in scored[:ELITE_SIZE]:
            next_population.append(item[2][:])
        while len(next_population) < POP_SIZE:
            next_population.append(
                make_child(start, select_parent(scored, total_weight), select_parent(scored, total_weight))
            )
        population = next_population

    return make_result(start, None, None, start_time, fitness_evaluations, generations)
