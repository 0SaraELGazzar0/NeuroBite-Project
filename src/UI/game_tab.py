import copy
import math
import time

import streamlit as st

from src.Game.game import create_game_state, make_move
from src.Game.algorithms.MCTS import run_mcts
from src.Game.algorithms.evaluation import evaluate_state
from src.Game.algorithms.miniMax import (
    estimate_player_recipe,
    get_ai_move as minimax_move,
)


ALGOS = {
    "minimax": "Minimax",
    "mcts": "MCTS"
}

MCTS_ITERATIONS = 100


def estimate_win_prob(game_state, item):

    child = copy.deepcopy(game_state)

    make_move(child, "ai", item)

    if child["game_over"]:

        results = {
            "ai": 100.0,
            "player": 0.0,
            "draw": 50.0
        }

        return results.get(child["winner"], 50.0)

    guessed = copy.deepcopy(child)

    guessed["player_recipe"] = {
        "ingredients": estimate_player_recipe(child)
    }

    score = evaluate_state(guessed)

    probability = 100.0 / (1.0 + math.exp(-score / 20.0))

    return round(probability, 1)


def ai_move(game_state, algo="minimax"):

    if game_state["game_over"] or game_state["current_turn"] != "ai":
        raise ValueError("It is not AI's turn!")

    start = time.perf_counter()

    if algo == "mcts":

        item = run_mcts(
            game_state,
            iterations=MCTS_ITERATIONS
        )

    elif algo == "minimax":

        result = minimax_move(
            game_state,
            algo="minimax"
        )

        item = result["chosen_item"]

    else:

        raise ValueError("Algorithm must be 'minimax' or 'mcts'.")

    if item not in game_state["table"]:
        raise ValueError("AI returned an invalid move!")

    win_prob = estimate_win_prob(game_state, item)

    elapsed = round(
        (time.perf_counter() - start) * 1000,
        1
    )

    return {
        "chosen_item": item,
        "win_prob": win_prob,
        "time_ms": elapsed
    }


def new_game():

    st.session_state.game = create_game_state()

    st.session_state.last_ai = None


def ai_turn():

    game = st.session_state.game

    result = ai_move(
        game,
        st.session_state.get("algo", "minimax")
    )

    make_move(
        game,
        "ai",
        result["chosen_item"]
    )

    st.session_state.last_ai = result


def player_pick(item):

    game = st.session_state.game

    make_move(game, "player", item)

    if not game["game_over"]:
        ai_turn()


def render_game_tab():

    if "game" not in st.session_state:
        new_game()

    game = st.session_state.game

    over = game["game_over"]

    st.radio(
        "AI algorithm",
        list(ALGOS.keys()),
        format_func=ALGOS.get,
        key="algo",
        horizontal=True,
        disabled=game["player_moves"] > 0 and not over
    )

    left, right = st.columns(2)

    with left:

        st.markdown("**Your recipe**")

        st.write(game["player_recipe"]["name"])

        st.write(
            ", ".join(game["player_recipe"]["ingredients"])
        )

        st.markdown("**You collected**")

        st.write(", ".join(game["player_items"]) or "-")

    with right:

        st.markdown("**AI recipe**")

        st.write("Hidden")

        st.markdown("**AI collected**")

        st.write(", ".join(game["ai_items"]) or "-")

    st.markdown("### Table")

    if over:

        st.write(", ".join(game["table"]))

    else:

        columns = st.columns(4)

        for index, item in enumerate(list(game["table"])):

            with columns[index % 4]:

                if st.button(
                    item,
                    key=f"pick_{item}",
                    disabled=game["current_turn"] != "player"
                ):

                    player_pick(item)

                    st.rerun()

    last_ai = st.session_state.get("last_ai")

    if last_ai:

        st.caption(
            f"Last AI move: {last_ai['chosen_item']} | "
            f"Win probability: {last_ai['win_prob']}% | "
            f"{last_ai['time_ms']} ms"
        )

    st.caption(
        f"Moves - You: {game['player_moves']}/4 | "
        f"AI: {game['ai_moves']}/4"
    )

    if over:

        if game["winner"] == "player":

            st.success("You win!")

        elif game["winner"] == "ai":

            st.error("AI wins!")

        else:

            st.info("Draw.")

        if st.button("New game"):

            new_game()

            st.rerun()


if __name__ == "__main__":

    render_game_tab()

    