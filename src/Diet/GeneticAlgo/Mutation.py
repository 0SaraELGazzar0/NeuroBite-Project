
import random

from src.Data.data import MEALS


# Separate meals according to their types
meal_pools = {
    "breakfast": [
        meal for meal in MEALS
        if meal["type"] == "breakfast"
    ],

    "lunch": [
        meal for meal in MEALS
        if meal["type"] == "lunch"
    ],

    "dinner": [
        meal for meal in MEALS
        if meal["type"] == "dinner"
    ]
}


# Mutate a chromosome
def mutate(chromosome, mutation_rate=0.1):

    mutated_chromosome = chromosome.copy()

    # Visit each gene
    for i in range(len(mutated_chromosome)):

        # Decide whether this gene should mutate
        if random.random() < mutation_rate:

            current_meal = mutated_chromosome[i]
            meal_type = current_meal["type"]

            # Get alternative meals of the same type
            alternatives = [
                meal for meal in meal_pools[meal_type]
                if meal["name"] != current_meal["name"]
            ]

            # Replace the current meal
            if alternatives:
                mutated_chromosome[i] = random.choice(alternatives)

    return mutated_chromosome
