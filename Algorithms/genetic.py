import random
from Base.grid import PUZZLE, TARGET, apply_move, copy_state, exit_blockers, is_solved, legal_moves
from Base.randomizer import MAX_LEN, random_seq

POP_SIZE = 80
MAX_GEN = 200
CROSS_RATE = 0.8
MUT_RATE = 0.4
ELITISM = 2


def board_score(state):
    blockers = exit_blockers(state)
    return state[TARGET][1] * 30 + (100 if blockers == 0 else 0) - blockers * 40


def evaluate(start, seq):
    sim, executed, invalid, repeats = copy_state(start), [], 0, 0
    visited = {tuple(tuple(v) for v in sim.values())}
    best_score = board_score(sim)
    for move in seq:
        if apply_move(sim, move):
            executed.append(move)
            key = tuple(tuple(v) for v in sim.values())
            repeats += key in visited
            visited.add(key)
            best_score = max(best_score, board_score(sim))
            if is_solved(sim):
                return 10000 - len(executed) * 10 - invalid * 20, True, executed, sim
        else:
            invalid += 1
    return 0.7 * board_score(sim) + 0.3 * best_score - invalid * 10 - repeats * 15, False, executed, sim


def crossover(p1, p2):
    if random.random() > CROSS_RATE or len(p1) < 2 or len(p2) < 2:
        return list(p1), list(p2)
    c1, c2 = random.randint(1, len(p1) - 1), random.randint(1, len(p2) - 1)
    return (p1[:c1] + p2[c2:])[:MAX_LEN], (p2[:c2] + p1[c1:])[:MAX_LEN]


def mutate(seq, start):
    if random.random() > MUT_RATE or not seq:
        return seq
    mutated, idx, sim = list(seq), random.randrange(len(seq)), copy_state(start)
    for m in mutated[:idx]:
        apply_move(sim, m)
    if random.random() < 0.5 and (moves := legal_moves(sim)):
        mutated[idx] = random.choice(moves)
        return mutated
    return mutated[:idx] + random_seq(sim, random.randint(2, max(2, MAX_LEN - idx)))


def solve(start=PUZZLE, on_progress=None, seed=None):
    if seed is not None:
        random.seed(seed)
    pop = [random_seq(start) for _ in range(POP_SIZE)]
    best = None
    for gen in range(1, MAX_GEN + 1):
        res = [evaluate(start, c) for c in pop]
        ranked = sorted(range(POP_SIZE), key=lambda i: res[i][0], reverse=True)
        top = res[ranked[0]]
        improved = best is None or top[0] > best[0]
        if improved:
            best = top
        if on_progress:
            on_progress(gen, best[0], best[2], best[3], improved)
        if best[1]:
            check = copy_state(start)
            if all(apply_move(check, m) for m in best[2]) and is_solved(check):
                return True, gen, best[0], best[2], check
        nxt = [list(pop[i]) for i in ranked[:ELITISM]]
        while len(nxt) < POP_SIZE:
            p1 = pop[max(random.sample(range(POP_SIZE), 3), key=lambda i: res[i][0])]
            p2 = pop[max(random.sample(range(POP_SIZE), 3), key=lambda i: res[i][0])]
            for child in crossover(p1, p2):
                if len(nxt) < POP_SIZE:
                    nxt.append(mutate(child, start))
        pop = nxt
    return False, MAX_GEN, best[0], best[2], best[3]
