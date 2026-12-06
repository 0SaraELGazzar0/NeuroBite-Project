
from src.Diet.GeneticAlgo.geneticEngine import run_genetic_algorithm


def main():

    print("=" * 45)
    print("       NeuroBite - Smart Diet Planner")
    print("=" * 45)

    # User inputs
    target_calories = int(input("Enter daily calories target: "))
    target_protein = float(input("Enter daily protein target (g): "))
    max_budget = float(input("Enter maximum daily budget: "))

    print("\nGenerating your meal plan...\n")

    result = run_genetic_algorithm(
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

    # Display meal plan
    print("=" * 45)
    print("           YOUR DAILY MEAL PLAN")
    print("=" * 45)

    for meal in result["best_chromosome"]:

        print(f"\n{meal['type'].upper()}: {meal['name']}")
        print(f"Calories: {meal['calories']} kcal")
        print(f"Protein: {meal['protein']} g")
        print(f"Price: {meal['price']}")

    # Display totals
    totals = result["totals"]

    print("\n" + "=" * 45)
    print("               DAILY SUMMARY")
    print("=" * 45)

    print(f"Total Calories: {totals['calories']} kcal")
    print(f"Total Protein: {totals['protein']} g")
    print(f"Total Price: {totals['price']}")
    print(f"Best Fitness: {result['best_fitness']:.4f}")

    print("\nFitness History:")
    print(f"Initial Best: {result['fitness_history'][0]:.4f}")
    print(f"Final Best: {result['fitness_history'][-1]:.4f}")

    # Check constraints
    print("\n" + "=" * 45)
    print("              TARGET CHECK")
    print("=" * 45)

    if totals["price"] <= max_budget:
        print("Budget: Within budget")
    else:
        print("Budget: Exceeds budget")

    print(
        f"Calories difference: "
        f"{totals['calories'] - target_calories} kcal"
    )

    print(
        f"Protein difference: "
        f"{totals['protein'] - target_protein} g"
    )


if __name__ == "__main__":
    main()
