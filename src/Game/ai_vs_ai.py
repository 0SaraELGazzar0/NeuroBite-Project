import copy
import math
import time

from src.Game.game import make_move
from src.Game.algorithms.miniMax import (
    get_ai_move,
    estimate_player_recipe
)
from src.Game.algorithms.MCTS import run_mcts
from src.Game.algorithms.evaluation import evaluate_state


MCTS_ITERATIONS = 100


def create_ai_perspective(game_state, player):
    """
    Convert the selected player's perspective
    so the selected AI becomes the internal AI.
    """

    state = copy.deepcopy(game_state)

    if player == "ai":
        return state

    if player != "player":
        raise ValueError("Invalid player!")

    state["ai_recipe"], state["player_recipe"] = (
        state["player_recipe"],
        state["ai_recipe"]
    )

    state["ai_items"], state["player_items"] = (
        state["player_items"],
        state["ai_items"]
    )

    state["ai_moves"], state["player_moves"] = (
        state["player_moves"],
        state["ai_moves"]
    )

    state["current_turn"] = "ai"

    return state


def calculate_win_probability(
    game_state,
    player,
    search_after=False
):
    """
    Estimate win probability using observable information
    and an estimated opponent recipe.
    """

    if game_state["game_over"]:

        if game_state["winner"] == player:
            return 100.0

        if game_state["winner"] == "draw":
            return 50.0

        return 0.0

    state = create_ai_perspective(
        game_state,
        player
    )

    # Estimate the opponent's hidden recipe.
    estimated_recipe = estimate_player_recipe(
        state,
        search_after=search_after
    )

    estimated_state = copy.deepcopy(state)

    estimated_state["player_recipe"] = {
        "ingredients": estimated_recipe
    }

    # Evaluate the estimated state.
    score = evaluate_state(estimated_state)

    probability = 100.0 / (
        1.0 + math.exp(
            -max(-500, min(500, score / 20.0))
        )
    )

    return round(probability, 1)


def get_ai_vs_ai_move(
    game_state,
    algo,
    mcts_iterations=MCTS_ITERATIONS,
    minimax_depth=None
):
    """
    Select a move for Minimax or MCTS
    without modifying the original game state.
    """

    if game_state["game_over"]:
        raise ValueError("The game is already over!")

    if not game_state["table"]:
        raise ValueError("The table is empty!")

    if algo not in ("minimax", "mcts"):
        raise ValueError("Algorithm must be minimax or mcts!")

    current_player = game_state["current_turn"]

    if algo == "minimax" and current_player != "player":
        raise ValueError("Minimax must play as player!")

    if algo == "mcts" and current_player != "ai":
        raise ValueError("MCTS must play as ai!")

    start = time.perf_counter()

    state = create_ai_perspective(
        game_state,
        current_player
    )

    if algo == "minimax":

        result = get_ai_move(
            state,
            algo="minimax",
            depth=minimax_depth,
            search_after=True
        )

        chosen_item = result["chosen_item"]

    else:

        chosen_item = run_mcts(
            state,
            iterations=mcts_iterations
        )

    elapsed = round(
        (time.perf_counter() - start) * 1000,
        1
    )

    if chosen_item not in game_state["table"]:
        raise ValueError("AI selected an invalid ingredient!")

    # Simulate the selected move.
    simulated_state = copy.deepcopy(state)

    make_move(
        simulated_state,
        "ai",
        chosen_item
    )

    # Estimate probability without revealing
    # the opponent's actual hidden recipe.
    win_prob = calculate_win_probability(
        simulated_state,
        "ai",
        search_after=(current_player == "player")
    )

    return {
        "chosen_item": chosen_item,
        "win_prob": win_prob,
        "time_ms": elapsed,
        "algorithm": algo,
        "player": current_player
    }


def play_ai_vs_ai_turn(
    game_state,
    mcts_iterations=MCTS_ITERATIONS,
    minimax_depth=None
):
    """
    Execute one AI vs AI turn and update the real game state.
    """

    if game_state["game_over"]:
        raise ValueError("The game is already over!")

    if game_state["current_turn"] == "player":

        algo = "minimax"

    else:

        algo = "mcts"

    result = get_ai_vs_ai_move(
        game_state,
        algo,
        mcts_iterations,
        minimax_depth
    )

    # Apply the selected move to the original game.
    make_move(
        game_state,
        result["player"],
        result["chosen_item"]
    )

    result["game_over"] = game_state["game_over"]
    result["winner"] = game_state["winner"]

    return result