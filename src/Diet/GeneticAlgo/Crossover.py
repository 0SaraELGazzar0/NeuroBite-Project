
import random


# Perform single-point crossover between two parents
def crossover(parent1, parent2, crossover_rate=0.8):

    if len(parent1) != len(parent2):
        raise ValueError("Parents must have the same chromosome length.")

    # No crossover: return copies of the parents
    if random.random() > crossover_rate:
        return parent1.copy(), parent2.copy()

    # Choose a cut point between genes
    cut_point = random.randint(1, len(parent1) - 1)

    # Generate two offspring
    child1 = parent1[:cut_point] + parent2[cut_point:]
    child2 = parent2[:cut_point] + parent1[cut_point:]

    return child1, child2
