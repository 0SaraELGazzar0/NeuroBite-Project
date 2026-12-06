from src.Data.data import MEALS
import random

# Separate meals according to their slots
breakfasts = [meal for meal in MEALS if meal["type"] == "breakfast"]
lunches = [meal for meal in MEALS if meal["type"] == "lunch"]
dinners = [meal for meal in MEALS if meal["type"] == "dinner"]


# Create one chromosome (a daily meal plan)
def create_chromosome():
    chromosome = [
        random.choice(breakfasts),
        random.choice(lunches),
        random.choice(dinners)
    ]

    return chromosome

def create_population(population_size):

    population = []

    for i in range(population_size):

        chromosome = create_chromosome()
        population.append(chromosome)

    return population
