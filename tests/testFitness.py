
from src.Diet.GeneticAlgo.Fitness import (
    calculate_totals,
    fitness_function
)


def test_calculate_totals():

    chromosome = [
        {"name": "Breakfast", "calories": 300, "protein": 20, "price": 25},
        {"name": "Lunch", "calories": 600, "protein": 40, "price": 60},
        {"name": "Dinner", "calories": 500, "protein": 30, "price": 45}
    ]

    calories, protein, price = calculate_totals(chromosome)

    assert calories == 1400
    assert protein == 90
    assert price == 130


def test_perfect_fitness():

    chromosome = [
        {"calories": 500, "protein": 30, "price": 40},
        {"calories": 800, "protein": 40, "price": 60},
        {"calories": 700, "protein": 30, "price": 50}
    ]

    fitness = fitness_function(
        chromosome,
        target_calories=2000,
        target_protein=100,
        max_budget=180
    )

    assert fitness == 1.0


def test_budget_penalty():

    chromosome = [
        {"calories": 500, "protein": 30, "price": 80},
        {"calories": 800, "protein": 40, "price": 70},
        {"calories": 700, "protein": 30, "price": 60}
    ]

    fitness = fitness_function(
        chromosome,
        target_calories=2000,
        target_protein=100,
        max_budget=180
    )

    assert 0 < fitness < 1


def test_invalid_inputs():

    chromosome = [
        {"calories": 500, "protein": 30, "price": 40}
    ]

    try:
        fitness_function(chromosome, 0, 100, 180)
        assert False, "Expected ValueError"

    except ValueError:
        pass
