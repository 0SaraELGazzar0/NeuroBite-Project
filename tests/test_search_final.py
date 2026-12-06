import pytest

from src.Data.data import RULES, DISH_RAW_REQUIREMENTS

from src.Search.uninformed.uninformed import run_search

from src.Search.informed.informed import (
    uniform_cost_search,
    a_star_search,
    compare_algorithms,
)


ALGORITHMS = ["DFS", "BFS", "DLS", "UCS", "A*"]


def execute_search(ingredients, algorithm):
    if algorithm == "UCS":
        return uniform_cost_search(ingredients)

    if algorithm == "A*":
        return a_star_search(ingredients)

    return run_search(
        ingredients,
        algorithm,
        depth_limit=10
    )


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_success_contract(algorithm):
    result = execute_search(
        ["eggs", "oil", "cheese"],
        algorithm
    )

    assert result["status"] == "success"
    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 9
    assert result["path_length"] == 2
    assert result["graphviz_chart"] is not None


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_failure_contract(algorithm):
    result = execute_search(
        ["water", "oil"],
        algorithm
    )

    assert result["status"] == "failure"
    assert result["goal_dish"] is None
    assert result["total_cost"] is None
    assert result["steps"] == []


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_initial_goal_contract(algorithm):
    result = execute_search(
        ["Omelette"],
        algorithm
    )

    assert result["status"] == "success"
    assert result["total_cost"] == 0
    assert result["path_length"] == 0


@pytest.mark.parametrize(
    "dish",
    list(DISH_RAW_REQUIREMENTS)
)
def test_informed_optimality(dish):
    ingredients = DISH_RAW_REQUIREMENTS[dish]

    ucs = uniform_cost_search(
        ingredients,
        goals={dish},
        draw_graph=False
    )

    astar = a_star_search(
        ingredients,
        goals={dish},
        draw_graph=False
    )

    assert ucs["status"] == "success"
    assert astar["status"] == "success"
    assert ucs["total_cost"] == astar["total_cost"]


def test_pizza_cheapest_path():
    ingredients = [
        "flour",
        "water",
        "oil",
        "tomato",
        "garlic",
        "cheese",
        "bread"
    ]

    for search in [uniform_cost_search, a_star_search]:
        result = search(
            ingredients,
            goals={"Cheese Pizza"},
            draw_graph=False
        )

        assert result["goal_dish"] == "Cheese Pizza"
        assert result["total_cost"] == 36
        assert result["path_length"] == 4


def test_rules_generator():
    result = uniform_cost_search(
        ["eggs", "oil", "cheese"],
        rules=iter(RULES),
        draw_graph=False
    )

    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 9


def test_failed_comparison():
    ucs = uniform_cost_search(
        ["water", "oil"],
        draw_graph=False
    )

    astar = a_star_search(
        ["water", "oil"],
        draw_graph=False
    )

    comparison = compare_algorithms(ucs, astar)

    assert comparison["both_solved"] is False
    assert comparison["same_cost"] is False