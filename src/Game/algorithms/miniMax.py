import copy
import time

from src.Game.algorithms.evaluation import evaluate_state
from src.Game.game import make_move

MAX_MOVES = 4


def minimax(game_state, depth, alpha, beta, maximizing):
    if game_state["game_over"] or depth == 0:
        return evaluate_state(game_state)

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
