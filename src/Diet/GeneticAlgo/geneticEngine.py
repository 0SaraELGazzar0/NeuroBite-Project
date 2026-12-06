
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
    if population_size < 2:
        raise ValueError("Population size must be at least 2.")

    if generations < 1:
        raise ValueError("Generations must be at least 1.")

    if elite_size < 1 or elite_size >= population_size:
        raise ValueError(
            "Elite size must be at least 1 and smaller than population size."
        )

    if not 0 <= crossover_rate <= 1:
        raise ValueError("Crossover rate must be between 0 and 1.")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1.")

    if tournament_size < 1:
        raise ValueError("Tournament size must be at least 1.")

    # 2. Create initial population
    population = create_population(population_size)

    fitness_history = []

    best_chromosome = None
    best_fitness = float("-inf")

    # 3. Start generations
    for generation in range(generations):

        # Evaluate current population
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

        # Update global best
        if current_best_fitness > best_fitness:
            best_fitness = current_best_fitness
            best_chromosome = current_best.copy()

        fitness_history.append(current_best_fitness)

        # 4. Preserve the best individuals
        elites = get_elites(
            population,
            target_calories,
            target_protein,
            max_budget,
            elite_size
        )

        new_population = elites.copy()

        # 5. Generate the remaining individuals
        while len(new_population) < population_size:

            # Select parents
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

            # Crossover
            child1, child2 = crossover(
                parent1,
                parent2,
                crossover_rate
            )

            # Mutation
            child1 = mutate(child1, mutation_rate)
            child2 = mutate(child2, mutation_rate)

            # Add children without exceeding population size
            new_population.append(child1)

            if len(new_population) < population_size:
                new_population.append(child2)

        # Move to the next generation
        population = new_population

    # 6. Calculate final meal plan totals
    calories, protein, price = calculate_totals(best_chromosome)

    return {
        "best_chromosome": best_chromosome,
        "best_fitness": best_fitness,
        "fitness_history": fitness_history,
        "totals": {
            "calories": calories,
            "protein": protein,
            "price": price
        }
    }
