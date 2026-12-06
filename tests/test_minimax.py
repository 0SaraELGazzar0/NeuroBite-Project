import pytest
from copy import deepcopy
from src.Game.game import create_game_state, make_move
from src.Game.algorithms import miniMax


def test_no_hidden_recipe_leakage(monkeypatch):

    state = {
        "player_recipe": {
            "name": "Mac and Cheese",
            "ingredients": ("pasta", "milk", "cheese")
        },
        "ai_recipe": {
            "name": "Omelette",
            "ingredients": ("eggs", "cheese", "milk")
        },
        "table": [
            "eggs", "cheese", "milk", "pasta",
            "beef", "garlic", "water"
        ],
        "player_items": ["potato"],
        "ai_items": [],
        "player_moves": 1,
        "ai_moves": 0,
        "current_turn": "ai",
        "game_over": False,
        "winner": None
    }

    original = deepcopy(state)

    estimated_recipe = miniMax.estimate_player_recipe(state)

    actual_recipe = set(state["player_recipe"]["ingredients"])

    assert estimated_recipe == {"beef", "potato", "garlic"}

    assert estimated_recipe != actual_recipe

    def checked_move(child, player, item):

        assert set(
            child["player_recipe"]["ingredients"]
        ) == estimated_recipe

        return make_move(child, player, item)

    monkeypatch.setattr(miniMax, "make_move", checked_move)

    result = miniMax.get_ai_move(state, depth=2)

    assert result["chosen_item"] in state["table"]

    assert state == original


def test_estimate_excludes_impossible_recipes():

    state = {
        "ai_recipe": {
            "ingredients": ("eggs", "cheese", "milk")
        },
        "table": [
            "cheese", "milk", "pasta",
            "garlic", "potato", "beef"
        ],
        "player_items": ["water"],
        "ai_items": ["eggs"]
    }

    estimated = miniMax.estimate_player_recipe(state)

    assert estimated == {"beef", "potato", "garlic"}

@pytest.mark.parametrize("depth", [-5, 0, 2.5, "hello", True, False])
def test_invalid_depth(depth):
    state = create_game_state()

    make_move(state, "player", state["table"][0])

    with pytest.raises(ValueError, match="Depth must be a positive integer"):
        miniMax.get_ai_move(state, depth=depth)


def test_minimax_immediate_win():

    state = {
        "player_recipe": {
            "name": "Mac and Cheese",
            "ingredients": ("pasta", "milk", "cheese")
        },
        "ai_recipe": {
            "name": "Omelette",
            "ingredients": ("eggs", "cheese", "milk")
        },
        "table": ["milk", "water", "garlic", "beef"],
        "player_items": ["pasta", "potato"],
        "ai_items": ["eggs", "cheese"],
        "player_moves": 2,
        "ai_moves": 2,
        "current_turn": "ai",
        "game_over": False,
        "winner": None
    }

    result = miniMax.get_ai_move(state, depth=2)

    assert result["chosen_item"] == "milk"


def test_minimax_immediate_win():

    state = {
        "player_recipe": {
            "name": "Mac and Cheese",
            "ingredients": ("pasta", "milk", "cheese")
        },
        "ai_recipe": {
            "name": "Omelette",
            "ingredients": ("eggs", "cheese", "milk")
        },
        "table": ["milk", "water", "garlic", "beef"],
        "player_items": ["pasta", "potato"],
        "ai_items": ["eggs", "cheese"],
        "player_moves": 2,
        "ai_moves": 2,
        "current_turn": "ai",
        "game_over": False,
        "winner": None
    }

    result = miniMax.get_ai_move(state, depth=2)

    assert result["chosen_item"] == "milk"

def test_minimax_blocks_opponent():

    state = {
        "player_recipe": {
            "name": "Mac and Cheese",
            "ingredients": ("pasta", "milk", "cheese")
        },
        "ai_recipe": {
            "name": "Omelette",
            "ingredients": ("eggs", "cheese", "milk")
        },
        "table": [
            "eggs", "garlic", "water",
            "beef", "cheese"
        ],
        "player_items": ["pasta", "milk"],
        "ai_items": ["potato"],
        "player_moves": 2,
        "ai_moves": 1,
        "current_turn": "ai",
        "game_over": False,
        "winner": None
    }

    result = miniMax.get_ai_move(state, depth=2)

    assert result["chosen_item"] == "cheese"