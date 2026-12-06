
# Calculate the total calories, protein, and price
def calculate_totals(chromosome):

    total_calories = sum(
        meal["calories"] for meal in chromosome
    )

    total_protein = sum(
        meal["protein"] for meal in chromosome
    )

    total_price = sum(
        meal["price"] for meal in chromosome
    )

    return total_calories, total_protein, total_price


# Evaluate the quality of a chromosome
def fitness_function(
    chromosome,
    target_calories,
    target_protein,
    max_budget
):

    # Validate user inputs
    if target_calories <= 0 or target_protein <= 0 or max_budget <= 0:
        raise ValueError("Targets and budget must be greater than zero.")

    # Calculate daily totals
    calories, protein, price = calculate_totals(chromosome)

    # Calculate calorie error
    calorie_error = (
        abs(calories - target_calories) / target_calories
    )

    # Calculate protein error
    protein_error = (
        abs(protein - target_protein) / target_protein
    )

    # Calculate budget penalty
    budget_penalty = (
        max(0, price - max_budget) / max_budget
    )

    # Assign weights
    calorie_weight = 0.4
    protein_weight = 0.4
    budget_weight = 0.2

    # Calculate total penalty
    penalty = (
        calorie_weight * calorie_error
        + protein_weight * protein_error
        + budget_weight * budget_penalty
    )

    # Convert penalty into fitness
    fitness = 1 / (1 + penalty)

    return fitness
