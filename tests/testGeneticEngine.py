
import pytest

from src.Diet.GeneticAlgo.geneticEngine import run_genetic_algorithm


def test_genetic_algorithm_result():
    result = run_genetic_algorithm(
        target_calories=1600,
        target_protein=80,
        max_budget=150,
        population_size=10,
        generations=5,
        elite_size=2
    )

    assert "best_chromosome" in result
    assert "best_fitness" in result
    assert "fitness_history" in result
    assert "totals" in result

    assert len(result["best_chromosome"]) == 3
    assert len(result["fitness_history"]) == 5

    assert 0 < result["best_fitness"] <= 1


def test_fitness_history_does_not_decrease():
    result = run_genetic_algorithm(
        target_calories=1600,
        target_protein=80,
        max_budget=150,
        population_size=10,
        generations=10,
        elite_size=2
    )

    history = result["fitness_history"]

    for i in range(1, len(history)):
        assert history[i] >= history[i - 1]


def test_invalid_population_size():
    with pytest.raises(ValueError):
        run_genetic_algorithm(
            target_calories=1600,
            target_protein=80,
            max_budget=150,
            population_size=1
        )


def test_invalid_mutation_rate():
    with pytest.raises(ValueError):
        run_genetic_algorithm(
            target_calories=1600,
            target_protein=80,
            max_budget=150,
            mutation_rate=1.5
        )
