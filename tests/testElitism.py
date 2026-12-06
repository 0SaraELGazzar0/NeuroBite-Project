
from src.Diet.GeneticAlgo import Elitism


def test_get_elites(monkeypatch):

    population = [
        [{"name": "A"}],
        [{"name": "B"}],
        [{"name": "C"}]
    ]

    scores = {
        "A": 0.5,
        "B": 0.9,
        "C": 0.7
    }

    def fake_fitness(chromosome, *args):
        return scores[chromosome[0]["name"]]

    monkeypatch.setattr(
        Elitism,
        "fitness_function",
        fake_fitness
    )

    elites = Elitism.get_elites(
        population,
        2000,
        100,
        180,
        elite_size=2
    )

    assert len(elites) == 2

    assert elites[0][0]["name"] == "B"
    assert elites[1][0]["name"] == "C"

    # Elites should be independent copies
    assert elites[0] is not population[1]


def test_empty_population():

    try:
        Elitism.get_elites([], 2000, 100, 180)
        assert False, "Expected ValueError"

    except ValueError:
        pass
