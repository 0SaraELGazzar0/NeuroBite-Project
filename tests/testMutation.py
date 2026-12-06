
from src.Diet.GeneticAlgo import Mutation


def test_mutation(monkeypatch):

    chromosome = [
        next(m for m in Mutation.MEALS if m["name"] == "Omelette"),
        next(m for m in Mutation.MEALS if m["name"] == "Chicken Rice"),
        next(m for m in Mutation.MEALS if m["name"] == "Cheese Pizza")
    ]

    original_names = [meal["name"] for meal in chromosome]

    # Force every gene to mutate
    monkeypatch.setattr(
        Mutation.random,
        "random",
        lambda: 0.0
    )

    # Always choose the first available alternative
    monkeypatch.setattr(
        Mutation.random,
        "choice",
        lambda alternatives: alternatives[0]
    )

    mutated = Mutation.mutate(
        chromosome,
        mutation_rate=1.0
    )

    assert len(mutated) == 3

    assert mutated[0]["type"] == "breakfast"
    assert mutated[1]["type"] == "lunch"
    assert mutated[2]["type"] == "dinner"

    # Every meal should have changed
    assert all(
        mutated[i]["name"] != original_names[i]
        for i in range(3)
    )

    # Original chromosome must remain unchanged
    assert [meal["name"] for meal in chromosome] == original_names


def test_no_mutation():

    chromosome = [
        next(m for m in Mutation.MEALS if m["name"] == "Omelette"),
        next(m for m in Mutation.MEALS if m["name"] == "Chicken Rice"),
        next(m for m in Mutation.MEALS if m["name"] == "Cheese Pizza")
    ]

    mutated = Mutation.mutate(
        chromosome,
        mutation_rate=0.0
    )

    assert mutated == chromosome
    assert mutated is not chromosome
