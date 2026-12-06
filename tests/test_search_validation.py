import pytest

from src.Search.validation import validate_search_state
from src.Search.uninformed.uninformed import run_search
from src.Search.informed.informed import (
    uniform_cost_search,
    a_star_search,
)


def execute_search(algorithm, ingredients):
    if algorithm == "UCS":
        return uniform_cost_search(ingredients, draw_graph=False)

    if algorithm == "A*":
        return a_star_search(ingredients, draw_graph=False)

    return run_search(ingredients, algorithm)


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS", "UCS", "A*"])
@pytest.mark.parametrize("ingredients", [
    ["eggs", "unknown"],
    "eggs",
    None,
    [123],
    123,
])
def test_invalid_ingredients(algorithm, ingredients):
    with pytest.raises(ValueError):
        execute_search(algorithm, ingredients)


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS", "UCS", "A*"])
def test_valid_ingredients(algorithm):
    result = execute_search(
        algorithm,
        ["eggs", "oil", "cheese"]
    )

    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 9


def test_duplicate_ingredients():
    result = validate_search_state(["eggs", "eggs", "oil"])

    assert result == frozenset({"eggs", "oil"})


def test_intermediate_items():
    result = validate_search_state(["fried_eggs", "cheese"])

    assert result == frozenset({"fried_eggs", "cheese"})


def test_finished_dish():
    result = validate_search_state(["Omelette"])

    assert result == frozenset({"Omelette"})


def test_empty_state():
    assert validate_search_state([]) == frozenset()


def test_custom_rules():
    rules = [
        {
            "inputs": ["x", "y"],
            "output": "z",
            "cost": 2,
            "action": "Combine x and y"
        }
    ]

    result = validate_search_state(
        ["x", "y"],
        rules=rules,
        goals={"z"}
    )

    assert result == frozenset({"x", "y"})