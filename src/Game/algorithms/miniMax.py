
import copy
import time

from src.Game.algorithms.evaluation import evaluate_state
from src.Game.game import make_move
from src.Data.data import GAME_RECIPES

MAX_MOVES = 4
WIN_SCORE = 1000


def estimate_player_recipe(game_state):
    ai_recipe = set(game_state["ai_recipe"]["ingredients"])
    player_items = set(game_state["player_items"])

    best = set()
    best_overlap = -1

    for recipe in GAME_RECIPES:
        ingredients = set(recipe["ingredients"])
        if ingredients == ai_recipe:
            continue
        overlap = len(ingredients & player_items)
        if overlap > best_overlap:
            best = ingredients
            best_overlap = overlap

    return best


def evaluate_with_estimate(game_state):
    guessed = dict(game_state)
    guessed["player_recipe"] = {"ingredients": estimate_player_recipe(game_state)}
    return evaluate_state(guessed)


def minimax(game_state, depth, alpha, beta, maximizing):
    if game_state["game_over"]:
        winner = game_state.get("winner")
        if winner == "ai":
            return WIN_SCORE
        if winner == "player":
            return -WIN_SCORE
        return 0

    if depth <= 0:
        return evaluate_with_estimate(game_state)

    if maximizing:
        best = float("-inf")
        for item in game_state["table"]:
            child = copy.deepcopy(game_state)
            make_move(child, "ai", item)
            score = minimax(child, depth - 1, alpha, beta, False)
            best = max(best, score)
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best

    best = float("inf")
    for item in game_state["table"]:
        child = copy.deepcopy(game_state)
        make_move(child, "player", item)
        score = minimax(child, depth - 1, alpha, beta, True)
        best = min(best, score)
        beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def get_ai_move(game_state, algo="minimax", depth=None):
    if algo != "minimax":
        raise ValueError("Only 'minimax' is supported here. MCTS is Task H.")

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

    best_item = None
    best_score = float("-inf")
    alpha = float("-inf")

    for item in game_state["table"]:
        child = copy.deepcopy(game_state)
        make_move(child, "ai", item)
        score = minimax(child, depth - 1, alpha, float("inf"), False)
        if score > best_score:
            best_score = score
            best_item = item
        alpha = max(alpha, best_score)

    time_ms = (time.perf_counter() - start) * 1000

    return {
        "chosen_item": best_item,
        "time_ms": time_ms,
    }

