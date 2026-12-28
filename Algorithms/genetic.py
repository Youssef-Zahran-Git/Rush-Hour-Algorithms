import random
import time

from Base.grid import TARGET, SIZE, apply_move, copy_state, legal_moves, is_solved, exit_blockers

POP_SIZE = 50
MAX_GEN = 100
MAX_LEN = 10

def random_sequence(start):
    board = copy_state(start)
    sequence = []
    for _ in range(MAX_LEN):
        moves = legal_moves(board)
        if not moves:
            break
        move = random.choice(moves)
        apply_move(board, move)
        sequence.append(move)
    return sequence

def run_chromosome(start, chromosome):
    board = copy_state(start)
    path = []
    for move in chromosome:
        if is_solved(board):
            break
        if apply_move(board, move):
            path.append(move)
    return board, path

def fitness(start, chromosome):
    board, path = run_chromosome(start, chromosome)
    front = board[TARGET][1] + board[TARGET][2]
    return exit_blockers(board), SIZE - front, len(path)

def crossover(p1, p2):
    length = min(len(p1), len(p2))
    if length < 2:
        return p1[:], p2[:]
    point = random.randint(1, length - 1)
    child1 = p1[:point] + p2[point:]
    child2 = p2[:point] + p1[point:]
    return child1, child2

def mutate(start, chromosome):
    if not chromosome:
        return []
    board = copy_state(start)
    child = chromosome[:]
    point = random.randrange(len(child))
    for i in range(len(child)):
        moves = legal_moves(board)
        if not moves:
            return child[:i]
        if i == point or child[i] not in moves:
            child[i] = random.choice(moves)
        apply_move(board, child[i])
    return child

def solve(start):
    start_time = time.perf_counter()
    population = []
    generations = 0

    for _ in range(POP_SIZE):
        population.append(random_sequence(start))

    for _ in range(MAX_GEN):
        generations += 1
        population.sort(key=lambda c: fitness(start, c))
        board, path = run_chromosome(start, population[0])

        if is_solved(board) or generations == MAX_GEN:
            break

        p1 = population[0]
        p2 = population[1]

        child1, child2 = crossover(p1, p2)
        population[0] = mutate(start, child1)
        population[1] = mutate(start, child2)

    solution = path if is_solved(board) else None

    return {
        "start_state": copy_state(start),
        "final_state": board,
        "solution": solution,
        "move_count": len(path) if solution is not None else None,
        "expanded_nodes": None,
        "time_seconds": time.perf_counter() - start_time,
        "generations": generations
    }
