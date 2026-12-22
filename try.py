from Base.grid import make_grid
from Base.randomizer import random_puzzle


state = random_puzzle()

print("State:")
print(state)

print("\nBoard:")
for row in make_grid(state):
    print(" ".join(row))