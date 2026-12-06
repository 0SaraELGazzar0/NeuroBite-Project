
import itertools
import random

from src.Data.data import MEALS
from src.Diet.GeneticAlgo.Fitness import (
    fitness_function,
    calculate_totals
)
from src.Diet.GeneticAlgo.geneticEngine import (
    run_genetic_algorithm
)


def exhaustive_search(
    target_calories,
    target_protein,
    max_budget
):
    breakfasts = [
        meal for meal in MEALS
        if meal["type"] == "breakfast"
    ]

    lunches = [
        meal for meal in MEALS
        if meal["type"] == "lunch"
    ]

    dinners = [
        meal for meal in MEALS
        if meal["type"] == "dinner"
    ]

    best_plan = None
    best_fitness = float("-inf")

    all_plans = itertools.product(
        breakfasts,
        lunches,
        dinners
    )

    for plan in all_plans:
        plan = list(plan)

        score = fitness_function(
            plan,
            target_calories,
            target_protein,
            max_budget
        )

        if score > best_fitness:
            best_fitness = score
            best_plan = plan

    return best_plan, best_fitness


def test_ga_against_exhaustive_search():

    target_calories = 1600
    target_protein = 80
    max_budget = 150

    # Find the optimal solution
    optimal_plan, optimal_fitness = exhaustive_search(
        target_calories,
        target_protein,
        max_budget
    )

    # Run GA with a reproducible random seed
    random.seed(42)

    ga_result = run_genetic_algorithm(
        target_calories=target_calories,
        target_protein=target_protein,
        max_budget=max_budget,
        population_size=50,
        generations=100,
        crossover_rate=0.8,
        mutation_rate=0.1,
        elite_size=2,
        tournament_size=3
    )

    ga_plan = ga_result["best_chromosome"]
    ga_fitness = ga_result["best_fitness"]

    # GA must never produce a score better than the true optimum
    assert ga_fitness <= optimal_fitness + 1e-9

    # Calculate the difference between both solutions
    fitness_gap = optimal_fitness - ga_fitness

    relative_gap = (
        fitness_gap / optimal_fitness
    ) * 100

    print("\n========== QUALITY COMPARISON ==========")

    print("Optimal plan:")
    for meal in optimal_plan:
        print("-", meal["name"])

    print("\nGA plan:")
    for meal in ga_plan:
        print("-", meal["name"])

    print("\nOptimal fitness:", optimal_fitness)
    print("GA fitness:", ga_fitness)
    print("Fitness gap:", fitness_gap)
    print("Relative gap:", relative_gap, "%")

    print("\nOptimal totals:", calculate_totals(optimal_plan))
    print("GA totals:", calculate_totals(ga_plan))

    print("=========================================")


def test_ga_robustness_across_scenarios():

    scenarios = [
        {
            "name": "Normal",
            "calories": 1600,
            "protein": 80,
            "budget": 150
        },
        {
            "name": "Tight Budget",
            "calories": 1500,
            "protein": 75,
            "budget": 100
        },
        {
            "name": "Higher Targets",
            "calories": 1800,
            "protein": 85,
            "budget": 180
        }
    ]

    seeds = [10, 20, 30, 40, 50]

    for scenario in scenarios:

        target_calories = scenario["calories"]
        target_protein = scenario["protein"]
        max_budget = scenario["budget"]

        # Find the true optimal solution
        optimal_plan, optimal_fitness = exhaustive_search(
            target_calories,
            target_protein,
            max_budget
        )

        results = []

        for seed in seeds:

            random.seed(seed)

            result = run_genetic_algorithm(
                target_calories=target_calories,
                target_protein=target_protein,
                max_budget=max_budget,
                population_size=20,
                generations=30,
                crossover_rate=0.8,
                mutation_rate=0.1,
                elite_size=2,
                tournament_size=3
            )

            plan = result["best_chromosome"]
            fitness = result["best_fitness"]

            # Check the returned plan structure
            assert len(plan) == 3

            assert [meal["type"] for meal in plan] == [
                "breakfast",
                "lunch",
                "dinner"
            ]

            # Check the returned totals
            calories, protein, price = calculate_totals(plan)

            assert result["totals"]["calories"] == calories
            assert result["totals"]["protein"] == protein
            assert result["totals"]["price"] == price

            # Check fitness validity
            assert 0 < fitness <= 1
            assert fitness <= optimal_fitness + 1e-9

            # Check that best fitness does not decrease
            history = result["fitness_history"]

            assert len(history) == 30

            for i in range(1, len(history)):
                assert history[i] >= history[i - 1]

            results.append(fitness)

        best_ga_fitness = max(results)
        average_ga_fitness = sum(results) / len(results)
        worst_ga_fitness = min(results)

        best_gap = (
            (optimal_fitness - best_ga_fitness)
            / optimal_fitness
        ) * 100

        average_gap = (
            (optimal_fitness - average_ga_fitness)
            / optimal_fitness
        ) * 100

        print(f"\n========== {scenario['name']} ==========")

        print("Optimal fitness:", optimal_fitness)
        print("Best GA fitness:", best_ga_fitness)
        print("Average GA fitness:", average_ga_fitness)
        print("Worst GA fitness:", worst_ga_fitness)

        print("Best relative gap:", best_gap, "%")
        print("Average relative gap:", average_gap, "%")

        print("=================================")
