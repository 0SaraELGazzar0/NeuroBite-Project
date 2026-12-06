
from src.Diet.GeneticAlgo.Chromosome import (
    create_chromosome,
    create_population
)


def test_create_chromosome():

    chromosome = create_chromosome()

    assert len(chromosome) == 3

    assert chromosome[0]["type"] == "breakfast"
    assert chromosome[1]["type"] == "lunch"
    assert chromosome[2]["type"] == "dinner"


def test_create_population():

    population = create_population(10)

    assert len(population) == 10

    for chromosome in population:
        assert len(chromosome) == 3

        assert chromosome[0]["type"] == "breakfast"
        assert chromosome[1]["type"] == "lunch"
        assert chromosome[2]["type"] == "dinner"
