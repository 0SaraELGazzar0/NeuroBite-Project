
import random

from src.Diet.GeneticAlgo.Fitness import fitness_function


# Select a parent using tournament selection
def tournament_selection(
    population,
    target_calories,
    target_protein,
    max_budget,
    tournament_size=3
):

    if not population:
        raise ValueError("Population cannot be empty.")

    tournament_size = min(tournament_size, len(population))

    # Randomly select chromosomes for the tournament
    contestants = random.sample(population, tournament_size)

    # Select the chromosome with the highest fitness
    winner = max(
        contestants,
        key=lambda chromosome: fitness_function(
            chromosome,
            target_calories,
            target_protein,
            max_budget
        )
    )

    return winner
