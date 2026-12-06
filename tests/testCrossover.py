
from src.Diet.GeneticAlgo.Crossover import crossover


def test_crossover():

    parent1 = ["Breakfast_A", "Lunch_A", "Dinner_A"]
    parent2 = ["Breakfast_B", "Lunch_B", "Dinner_B"]

    child1, child2 = crossover(
        parent1,
        parent2,
        crossover_rate=1.0
    )

    # Children must have the same length
    assert len(child1) == 3
    assert len(child2) == 3

    # First child must inherit the first gene from parent1
    assert child1[0] == parent1[0]

    # Second child must inherit the first gene from parent2
    assert child2[0] == parent2[0]

    # Every gene must come from the corresponding parents
    for i in range(3):
        assert child1[i] in [parent1[i], parent2[i]]
        assert child2[i] in [parent1[i], parent2[i]]

    # Parents must remain unchanged
    assert parent1 == ["Breakfast_A", "Lunch_A", "Dinner_A"]
    assert parent2 == ["Breakfast_B", "Lunch_B", "Dinner_B"]


def test_no_crossover():

    parent1 = ["B1", "L1", "D1"]
    parent2 = ["B2", "L2", "D2"]

    child1, child2 = crossover(
        parent1,
        parent2,
        crossover_rate=0.0
    )

    assert child1 == parent1
    assert child2 == parent2

    # They should be separate lists
    assert child1 is not parent1
    assert child2 is not parent2
