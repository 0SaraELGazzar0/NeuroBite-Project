import math

from src.Diet.GeneticAlgo.Chromosome import create_population
from src.Diet.GeneticAlgo.Fitness import (
    fitness_function,
    calculate_totals
)
from src.Diet.GeneticAlgo.Selection import tournament_selection
from src.Diet.GeneticAlgo.Crossover import crossover
from src.Diet.GeneticAlgo.Mutation import mutate
from src.Diet.GeneticAlgo.Elitism import get_elites


def run_genetic_algorithm(
    target_calories,
    target_protein,
    max_budget,
    population_size=50,
    generations=100,
    crossover_rate=0.8,
    mutation_rate=0.1,
    elite_size=2,
    tournament_size=3
):
    # 1. Validate inputs
    targets = {
        "target_calories": target_calories,
        "target_protein": target_protein,
        "max_budget": max_budget
    }

    for name, value in targets.items():
        if (
            type(value) not in (int, float)
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValueError(
                f"{name} must be a finite positive number."
            )

    integer_parameters = {
        "population_size": population_size,
        "generations": generations,
        "elite_size": elite_size,
        "tournament_size": tournament_size
    }

    for name, value in integer_parameters.items():
        if type(value) is not int:
            raise ValueError(f"{name} must be an integer.")

    if population_size < 2:
        raise ValueError("Population size must be at least 2.")

    if generations < 1:
        raise ValueError("Generations must be at least 1.")

    if elite_size < 1 or elite_size >= population_size:
        raise ValueError(
            "Elite size must be at least 1 and smaller than population size."
        )

    if tournament_size < 1:
        raise ValueError("Tournament size must be at least 1.")

    rates = {
        "crossover_rate": crossover_rate,
        "mutation_rate": mutation_rate
    }

    for name, value in rates.items():
        if (
            type(value) not in (int, float)
            or not math.isfinite(value)
            or not 0 <= value <= 1
        ):
            raise ValueError(
                f"{name} must be between 0 and 1."
            )

    # 2. Create initial population
    population = create_population(population_size)

    fitness_history = []
    best_chromosome = None
    best_fitness = float("-inf")

    # 3. Evaluate each generation
    for generation in range(generations):

        current_best = max(
            population,
            key=lambda chromosome: fitness_function(
                chromosome,
                target_calories,
                target_protein,
                max_budget
            )
        )

        current_best_fitness = fitness_function(
            current_best,
            target_calories,
            target_protein,
            max_budget
        )

        if current_best_fitness > best_fitness:
            best_fitness = current_best_fitness
            best_chromosome = current_best.copy()

        fitness_history.append(current_best_fitness)

        # Do not generate an unevaluated final population
        if generation == generations - 1:
            break

        # 4. Preserve elite chromosomes
        elites = get_elites(
            population,
            target_calories,
            target_protein,
            max_budget,
            elite_size
        )

        new_population = elites.copy()

        # 5. Generate offspring
        while len(new_population) < population_size:

            parent1 = tournament_selection(
                population,
                target_calories,
                target_protein,
                max_budget,
                tournament_size
            )

            parent2 = tournament_selection(
                population,
                target_calories,
                target_protein,
                max_budget,
                tournament_size
            )

            child1, child2 = crossover(
                parent1,
                parent2,
                crossover_rate
            )

            child1 = mutate(child1, mutation_rate)
            child2 = mutate(child2, mutation_rate)

            new_population.append(child1)

            if len(new_population) < population_size:
                new_population.append(child2)

        population = new_population

    # 6. Calculate final totals
    calories, protein, price = calculate_totals(
        best_chromosome
    )

    return {
        "best_chromosome": best_chromosome,
        "best_fitness": best_fitness,
        "fitness_history": fitness_history,
        "within_budget": price <= max_budget,
        "budget_exceeded_by": max(0, price - max_budget),
        "totals": {
            "calories": calories,
            "protein": protein,
            "price": price
        }
    }