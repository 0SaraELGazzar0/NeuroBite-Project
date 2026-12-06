
from src.Diet.GeneticAlgo.Fitness import fitness_function


# Preserve the best chromosomes from the current population
def get_elites(
    population,
    target_calories,
    target_protein,
    max_budget,
    elite_size=1
):

    if not population:
        raise ValueError("Population cannot be empty.")

    elite_size = min(elite_size, len(population))

    # Sort chromosomes by fitness in descending order
    ranked_population = sorted(
        population,
        key=lambda chromosome: fitness_function(
            chromosome,
            target_calories,
            target_protein,
            max_budget
        ),
        reverse=True
    )

    # Copy the best chromosomes
    elites = [
        chromosome.copy()
        for chromosome in ranked_population[:elite_size]
    ]

    return elites
