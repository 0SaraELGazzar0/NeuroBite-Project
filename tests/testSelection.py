
from src.Diet.GeneticAlgo import Selection


def test_tournament_selection(monkeypatch):

    population = [
        [{"name": "A"}],
        [{"name": "B"}],
        [{"name": "C"}]
    ]

    # Assign a fixed fitness to each chromosome
    scores = {
        "A": 0.5,
        "B": 0.9,
        "C": 0.7
    }

    def fake_fitness(chromosome, *args):
        return scores[chromosome[0]["name"]]

    # Replace the real fitness function for this test
    monkeypatch.setattr(
        Selection,
        "fitness_function",
        fake_fitness
    )

    winner = Selection.tournament_selection(
        population,
        target_calories=2000,
        target_protein=100,
        max_budget=180,
        tournament_size=3
    )

    assert winner[0]["name"] == "B"


def test_empty_population():

    try:
        Selection.tournament_selection([], 2000, 100, 180)
        assert False, "Expected ValueError"

    except ValueError:
        pass
