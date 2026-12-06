import copy
import time

from src.Game.algorithms.evaluation import evaluate_state
from src.Game.game import make_move
from src.Data.data import GAME_RECIPES


MAX_MOVES = 4
WIN_SCORE = 1000


def estimate_player_recipe(game_state, search_after=False):
    """
    Estimate the opponent's hidden recipe using visible information.
    """

    ai_recipe = set(game_state["ai_recipe"]["ingredients"])
    player_items = set(game_state["player_items"])

    # Reconstruct the original table
    original_table = (
        set(game_state["table"])
        | player_items
        | set(game_state["ai_items"])
    )

    # Find the AI recipe index
    ai_recipe_index = next(
        (
            index
            for index, recipe in enumerate(GAME_RECIPES)
            if set(recipe["ingredients"]) == ai_recipe
        ),
        None
    )

    if ai_recipe_index is None:
        return set()

    # Select possible opponent recipes
    if search_after:
        candidate_recipes = GAME_RECIPES[ai_recipe_index + 1:]
    else:
        candidate_recipes = GAME_RECIPES[:ai_recipe_index]

    best = set()
    best_overlap = -1

    for recipe in candidate_recipes:
        ingredients = set(recipe["ingredients"])

        # Ignore impossible recipes
        if not ingredients.issubset(original_table):
            continue

        overlap = len(ingredients & player_items)

        if overlap > best_overlap:
            best = ingredients
            best_overlap = overlap

    return best


def evaluate_with_estimate(game_state, search_after=False):
    """
    Evaluate the state using an estimated opponent recipe.
    """

    guessed = copy.deepcopy(game_state)

    guessed["player_recipe"] = {
        "ingredients": estimate_player_recipe(
            game_state,
            search_after
        )
    }

    return evaluate_state(guessed)


def minimax(
    game_state,
    depth,
    alpha,
    beta,
    maximizing,
    search_after=False
):
    """
    Minimax algorithm with Alpha-Beta pruning.
    """

    if game_state["game_over"]:
        winner = game_state.get("winner")

        if winner == "ai":
            return WIN_SCORE

        if winner == "player":
            return -WIN_SCORE

        return 0

    if depth <= 0:
        return evaluate_state(game_state)

    if maximizing:

        best = float("-inf")

        for item in game_state["table"]:

            child = copy.deepcopy(game_state)

            make_move(child, "ai", item)

            score = minimax(
                child,
                depth - 1,
                alpha,
                beta,
                False,
                search_after
            )

            best = max(best, score)
            alpha = max(alpha, best)

            if alpha >= beta:
                break

        return best

    else:

        best = float("inf")

        for item in game_state["table"]:

            child = copy.deepcopy(game_state)

            make_move(child, "player", item)

            score = minimax(
                child,
                depth - 1,
                alpha,
                beta,
                True,
                search_after
            )

            best = min(best, score)
            beta = min(beta, best)

            if alpha >= beta:
                break

        return best


def get_ai_move(
    game_state,
    algo="minimax",
    depth=None,
    search_after=False
):
    """
    Select the best move without using the opponent's actual recipe.
    """

    if algo != "minimax":
        raise ValueError(
            "Only 'minimax' is supported here. MCTS is Task H."
        )

    if game_state["game_over"]:
        raise ValueError("The game is already over!")

    if game_state["current_turn"] != "ai":
        raise ValueError("It is not the AI's turn!")

    if not game_state["table"]:
        raise ValueError("The table is empty!")

    start = time.perf_counter()

    if depth is None:
        depth = (
            (MAX_MOVES - game_state["ai_moves"])
            + (MAX_MOVES - game_state["player_moves"])
        )

    if type(depth) is not int or depth < 1:
        raise ValueError("Depth must be a positive integer!")

    # Estimate the opponent's hidden recipe
    estimated_recipe = estimate_player_recipe(
        game_state,
        search_after
    )

    if not estimated_recipe:
        raise ValueError("No valid opponent recipe found!")

    # Create an independent simulation state
    simulation_state = copy.deepcopy(game_state)

    # Replace the actual recipe before starting the search
    simulation_state["player_recipe"] = {
        "ingredients": estimated_recipe
    }

    best_item = None
    best_score = float("-inf")
    alpha = float("-inf")

    for item in simulation_state["table"]:

        child = copy.deepcopy(simulation_state)

        make_move(child, "ai", item)

        score = minimax(
            child,
            depth - 1,
            alpha,
            float("inf"),
            False,
            search_after
        )

        if score > best_score:
            best_score = score
            best_item = item

        alpha = max(alpha, best_score)

    time_ms = (
        time.perf_counter() - start
    ) * 1000

    return {
        "chosen_item": best_item,
        "time_ms": time_ms
    }