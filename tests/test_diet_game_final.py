import random
import pytest

from copy import deepcopy

from src.Diet.GeneticAlgo.geneticEngine import (
    run_genetic_algorithm
)

from src.Diet.GeneticAlgo.Fitness import (
    fitness_function,
    calculate_totals
)

from src.Game.game import create_game_state, make_move
from src.Game.algorithms.MCTS import run_mcts
from src.Game.algorithms.miniMax import estimate_player_recipe
from src.Game.ai_vs_ai import play_ai_vs_ai_turn


@pytest.mark.parametrize(
    "parameter,value",
    [
        ("target_calories", 0),
        ("target_protein", -1),
        ("max_budget", float("nan")),
        ("target_calories", float("inf")),
        ("target_protein", "80"),
        ("population_size", 2.5),
        ("generations", True),
        ("elite_size", 1.5),
        ("tournament_size", 0),
        ("mutation_rate", float("nan")),
        ("crossover_rate", 1.5),
    ]
)
def test_invalid_ga_inputs(parameter, value):

    parameters = {
        "target_calories": 1600,
        "target_protein": 80,
        "max_budget": 150
    }

    parameters[parameter] = value

    with pytest.raises(ValueError):
        run_genetic_algorithm(**parameters)


@pytest.mark.parametrize("generations", [1, 10, 50])
def test_ga_result(generations):

    random.seed(42)

    result = run_genetic_algorithm(
        1600,
        80,
        150,
        generations=generations
    )

    chromosome = result["best_chromosome"]
    history = result["fitness_history"]

    assert len(chromosome) == 3

    assert [meal["type"] for meal in chromosome] == [
        "breakfast",
        "lunch",
        "dinner"
    ]

    assert len(history) == generations

    assert all(
        0 < fitness <= 1
        for fitness in history
    )

    assert history == sorted(history)

    assert result["best_fitness"] == pytest.approx(
        fitness_function(chromosome, 1600, 80, 150)
    )

    calories, protein, price = calculate_totals(chromosome)

    assert result["totals"] == {
        "calories": calories,
        "protein": protein,
        "price": price
    }

    assert result["within_budget"] == (price <= 150)


def test_ga_impossible_budget():

    result = run_genetic_algorithm(
        1600,
        80,
        1,
        generations=10
    )

    assert result["within_budget"] is False
    assert result["budget_exceeded_by"] > 0

    assert result["budget_exceeded_by"] == (
        result["totals"]["price"] - 1
    )


def test_minimax_excludes_completed_recipe():

    state = {
        "ai_recipe": {
            "ingredients": ["eggs", "cheese", "milk"]
        },
        "player_items": ["beef", "potato", "garlic"],
        "ai_items": ["eggs", "water"],
        "table": ["pasta", "milk", "cheese"],
        "game_over": False
    }

    estimated = estimate_player_recipe(state)

    assert estimated == {"pasta", "milk", "cheese"}


def test_mcts_hidden_information():

    random.seed(42)

    state = create_game_state()

    make_move(
        state,
        "player",
        state["table"][0]
    )

    original = deepcopy(state)

    hidden_state = deepcopy(state)
    del hidden_state["player_recipe"]

    random.seed(100)
    first_move = run_mcts(state, iterations=50)

    random.seed(100)
    second_move = run_mcts(hidden_state, iterations=50)

    assert first_move == second_move
    assert first_move in state["table"]
    assert state == original


@pytest.mark.parametrize("seed", range(10))
def test_complete_ai_vs_ai_game(seed):

    random.seed(seed)

    state = create_game_state()

    turns = 0

    while not state["game_over"]:

        previous_table = state["table"].copy()
        previous_turn = state["current_turn"]

        result = play_ai_vs_ai_turn(
            state,
            mcts_iterations=50
        )

        assert result["chosen_item"] in previous_table
        assert result["player"] == previous_turn

        assert len(state["table"]) == len(previous_table) - 1

        assert 0 <= result["win_prob"] <= 100

        turns += 1

        assert turns <= 8

    assert state["winner"] in ["player", "ai", "draw"]