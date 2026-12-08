"""
Tab 4 - Showdown Game  (design: 'Ingredient Showdown: 1v1 Adversarial Drafting').

Uses the teammates' game engine WITHOUT changing it:
    src.Game.game                    create_game_state / make_move
    src.Game.algorithms.miniMax      Minimax + Alpha-Beta   (get_ai_move)
    src.Game.algorithms.MCTS         Monte Carlo Tree Search (run_mcts)
    src.Game.ai_vs_ai                calculate_win_probability / play_ai_vs_ai_turn

Modes
    * Player vs AI   : you draft against Minimax or MCTS
    * Spectator      : Minimax (plays as "player") vs MCTS (plays as "ai")
(src/UI/game_tab.py from Squad 3 is left untouched; this tab is the styled version.)
"""
import time

import streamlit as st

from src.Game.game import create_game_state, make_move
from src.Game.algorithms.MCTS import run_mcts
from src.Game.algorithms.miniMax import get_ai_move as minimax_move
from src.Game.ai_vs_ai import (
    MCTS_ITERATIONS,
    calculate_win_probability,
    play_ai_vs_ai_turn,
)
from src.UI import assets, theme
from src.UI.charts import render_line_chart

MODES = ["Player vs AI", "Spectator: Minimax vs MCTS"]
ALGOS = {"minimax": "Minimax (\u03b1-\u03b2 pruning)", "mcts": "MCTS (UCB1)"}
MAX_MOVES = 4


# ---------------------------------------------------------------- state
def _new_game(mode):
    st.session_state["sd"] = {
        "game": create_game_state(),
        "mode": mode,
        "log": [],
        "traj": [50.0],      # win chance of the human / Minimax side, in %
        "notes": ["Opening position"],
    }


def _sd(mode):
    sd = st.session_state.get("sd")
    if sd is None or sd["mode"] != mode:
        _new_game(mode)
        sd = st.session_state["sd"]
    return sd


def _record(sd, who, item, ms, ai_prob, algo_label):
    """Store one move. `ai_prob` is the win chance of the AI side (%)."""
    sd["log"].append({"who": who, "item": item, "ms": ms, "ai_prob": ai_prob, "algo": algo_label})
    sd["traj"].append(round(100 - ai_prob, 1))
    sd["notes"].append(f"{who} drafted {assets.pretty(item)}")


def _ai_reply(sd, algo):
    game = sd["game"]
    t0 = time.perf_counter()
    if algo == "mcts":
        item = run_mcts(game, iterations=MCTS_ITERATIONS)
    else:
        item = minimax_move(game, algo="minimax")["chosen_item"]
    ms = round((time.perf_counter() - t0) * 1000, 1)
    if item not in game["table"]:
        raise ValueError("The AI returned an ingredient that is not on the table.")
    make_move(game, "ai", item)
    _record(sd, "AI", item, ms, calculate_win_probability(game, "ai"), ALGOS[algo])


def _player_pick(item, algo):
    sd = st.session_state["sd"]
    game = sd["game"]
    make_move(game, "player", item)
    if game["game_over"]:
        sd["traj"].append(100.0 if game["winner"] == "player" else (50.0 if game["winner"] == "draw" else 0.0))
        sd["notes"].append(f"You drafted {assets.pretty(item)}")
        sd["log"].append({"who": "You", "item": item, "ms": 0, "ai_prob": 0, "algo": "human"})
        return
    p = calculate_win_probability(game, "ai")
    _record(sd, "You", item, 0, p, "human")
    _ai_reply(sd, algo)


def _spectator_step():
    sd = st.session_state["sd"]
    game = sd["game"]
    if game["game_over"]:
        return
    r = play_ai_vs_ai_turn(game)
    mover = "Minimax" if r["player"] == "player" else "MCTS"
    # r["win_prob"] is the MOVER's chance -> convert to Minimax's chance
    mm_prob = r["win_prob"] if r["player"] == "player" else round(100 - r["win_prob"], 1)
    sd["log"].append({"who": mover, "item": r["chosen_item"], "ms": r["time_ms"], "ai_prob": round(100 - mm_prob, 1), "algo": mover})
    sd["traj"].append(mm_prob)
    sd["notes"].append(f"{mover} drafted {assets.pretty(r['chosen_item'])}")


def _spectator_all():
    while not st.session_state["sd"]["game"]["game_over"]:
        _spectator_step()


# ---------------------------------------------------------------- html bits
def _moves_bar(used):
    return '<div class="nb-moves">' + "".join(f'<i class="{"on" if k < used else ""}"></i>' for k in range(MAX_MOVES)) + "</div>"


def _recipe_block(recipe, items, hidden=False):
    if hidden:
        slots = '<span class="nb-pill">Hidden</span> ' * 3
        return theme.H(f"""<div class="nb-note"><b>Secret recipe</b><br>{slots}</div>""")
    have = set(items)
    pills = "".join(
        f'<span class="nb-pill {"s" if i in have else ""}">{"&#10003; " if i in have else ""}{theme.esc(assets.pretty(i))}</span> '
        for i in recipe["ingredients"]
    )
    return theme.H(f"""<div class="nb-note"><b>{theme.esc(recipe['name'])}</b><br>{pills}</div>""")


def _basket(items, empty="Nothing drafted yet"):
    if not items:
        return f'<p class="nb-sub">{empty}</p>'
    return "".join(
        f'<div class="nb-step" style="padding:6px 0"><span class="n">{k}</span><span class="tx">'
        f'{assets.meta(i)[0]} {theme.esc(assets.pretty(i))}</span></div>' for k, i in enumerate(items, 1)
    )


def _slot_card(item, own_recipe, opp_recipe):
    emoji, kcal, sub = assets.meta(item)
    if item in own_recipe and item in opp_recipe:
        cls, tag, pill = "mine", "Shared ingredient", '<span class="nb-pill o">Double use</span>'
    elif item in own_recipe:
        cls, tag, pill = "mine", "Your recipe", '<span class="nb-pill o">Own</span>'
    elif item in opp_recipe:
        cls, tag, pill = "block", "Blocks the AI", '<span class="nb-pill a">Block</span>'
    else:
        cls, tag, pill = "", "Neutral", '<span class="nb-pill">Neutral</span>'
    return theme.H(f"""<div class="nb-slot {cls}"><div style="display:flex;justify-content:space-between;align-items:center">
        <span class="tg">{tag}</span>{pill}</div><div class="nm">{emoji} {theme.esc(assets.pretty(item))}</div>
        <div class="ds">{theme.esc(sub)}</div></div>""")


# ---------------------------------------------------------------- render
def render():
    theme.page_header(
        "Stage 07 \u2022 Adversarial flavor arena",
        "Ingredient Showdown: 1v1 Adversarial Drafting",
        "Draft ingredients from a shared table against Minimax (\u03b1-\u03b2 pruning) or Monte Carlo Tree Search. "
        "Complete your secret 3-ingredient recipe while blocking your opponent's.",
    )

    m1, m2, m3 = st.columns([1.5, 1.6, 0.8])
    with m1:
        mode = st.radio("Mode", MODES, key="sd_mode", horizontal=True, label_visibility="collapsed")
    spectator = mode == MODES[1]
    algo = "minimax"
    with m2:
        if not spectator:
            algo = st.radio("AI opponent", list(ALGOS), format_func=ALGOS.get, key="sd_algo",
                            horizontal=True, label_visibility="collapsed")
    sd = _sd(mode)
    with m3:
        if st.button("Reset match", key="sd_reset"):
            _new_game(mode)
            st.rerun()
    game = sd["game"]
    over = game["game_over"]

    p_rec, a_rec = game["player_recipe"], game["ai_recipe"]
    me_name = "Minimax" if spectator else "Your kitchen"
    ai_name = "MCTS" if spectator else ALGOS[algo]

    left, mid, right = st.columns([1, 1.75, 1], gap="medium")

    # ---- left: player
    with left:
        st.markdown(theme.H(f"""<div class="nb-card"><div class="nb-eyebrow o">{'Algorithm' if spectator else 'Human tactician'}</div>
        <div class="nb-h2">{me_name}</div>
        <div class="nb-eyebrow" style="margin:8px 0 4px">Secret recipe</div>
        {_recipe_block(p_rec, game['player_items'])}
        <div class="nb-eyebrow" style="margin:12px 0 0">Move budget &middot; {game['player_moves']} of {MAX_MOVES} used</div>
        {_moves_bar(game['player_moves'])}
        <div class="nb-eyebrow" style="margin:8px 0 2px">Drafted basket</div>{_basket(game['player_items'])}</div>"""),
            unsafe_allow_html=True)

    # ---- right: AI
    with right:
        last = sd["log"][-1] if sd["log"] else None
        tele = "<div>&gt; waiting for first AI move...</div>"
        if last and last["algo"] != "human":
            tele = (f"<div>&gt; engine: <em>{theme.esc(last['algo'])}</em></div>"
                    f"<div>&gt; picked: <em>{theme.esc(assets.pretty(last['item']))}</em></div>"
                    f"<div>&gt; decision time: <em>{last['ms']} ms</em></div>"
                    f"<div>&gt; AI win chance: <em>{last['ai_prob']}%</em></div>")
        st.markdown(theme.H(f"""<div class="nb-card"><div class="nb-eyebrow">{'Algorithm' if spectator else 'AI chef'}</div>
        <div class="nb-h2">{ai_name}</div>
        <div class="nb-eyebrow" style="margin:8px 0 4px">{'Secret recipe' if spectator else 'Confidential targets'}</div>
        {_recipe_block(a_rec, game['ai_items'], hidden=(not spectator and not over))}
        <div class="nb-eyebrow" style="margin:12px 0 0">Move budget &middot; {game['ai_moves']} of {MAX_MOVES} used</div>
        {_moves_bar(game['ai_moves'])}
        <div class="nb-eyebrow" style="margin:8px 0 2px">Drafted basket</div>{_basket(game['ai_items'])}
        <div class="nb-eyebrow" style="margin:12px 0 6px">Engine telemetry</div><div class="nb-console">{tele}</div></div>"""),
            unsafe_allow_html=True)

    # ---- centre: shared table
    with mid:
        turn = "Match finished" if over else ("Spectator mode" if spectator else (
            "Your turn: draft an ingredient" if game["current_turn"] == "player" else "AI is thinking..."))
        theme.md(f"""<div class="nb-card" style="padding:16px 20px;margin-bottom:10px"><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">
        <div><div class="nb-eyebrow">Zero-sum drafting pool</div><div class="nb-h2" style="margin:0">The shared pantry table</div></div>
        <div><span class="nb-pill s">{len(game['table'])} available</span> <span class="nb-pill">{8 - len(game['table'])} claimed</span></div></div>
        <p class="nb-sub" style="margin:8px 0 0">{theme.esc(turn)}. Every drafted item leaves the table for good.</p></div>""")

        own = set(p_rec["ingredients"])
        opp = set(a_rec["ingredients"]) if (spectator or over) else set()
        table = list(game["table"])
        for start in range(0, len(table), 2):
            cols = st.columns(2)
            for col, item in zip(cols, table[start:start + 2]):
                with col:
                    st.markdown(_slot_card(item, own, opp), unsafe_allow_html=True)
                    if not spectator:
                        st.button(f"Draft {assets.pretty(item)}", key=f"draft_{item}", type="primary",
                                  disabled=over or game["current_turn"] != "player",
                                  on_click=_player_pick, args=(item, algo))
        if not table:
            theme.md('<div class="nb-note">The pantry table is empty.</div>')

        if spectator and not over:
            b1, b2 = st.columns(2)
            with b1:
                st.button("Simulate next move", key="sd_step", on_click=_spectator_step)
            with b2:
                st.button("Play full match", key="sd_all", type="primary", on_click=_spectator_all)

    # ---- result banner
    if over:
        w = game["winner"]
        if spectator:
            msg = {"player": "Minimax wins!", "ai": "MCTS wins!"}.get(w, "Draw.")
        else:
            msg = {"player": "You win!", "ai": "The AI wins!"}.get(w, "Draw.")
        tone = "s" if w == "player" else ("o" if w == "ai" else "")
        theme.md(f'<div class="nb-note {tone}" style="margin:10px 0;font-size:16px"><b>{msg}</b> '
                 f'You collected {len(set(p_rec["ingredients"]) & set(game["player_items"]))}/3 target ingredients, '
                 f'the opponent {len(set(a_rec["ingredients"]) & set(game["ai_items"]))}/3.</div>')
        st.button("New match", key="sd_new", type="primary", on_click=_new_game, args=(mode,))

    # ---- bottom: trajectory + rules
    st.write("")
    c1, c2 = st.columns([1.2, 1], gap="large")
    who = "Minimax" if spectator else "You"
    with c1:
        theme.md(f'<div class="nb-eyebrow">Dynamic valuation engine</div><div class="nb-h2">Live win-expectancy trajectory</div>'
                 f'<p class="nb-sub">Estimated win chance after every move (hover for details). '
                 f'The AI only sees what is on the table, never your secret recipe.</p>')
        traj = sd["traj"]
        render_line_chart(
            [("Start" if k == 0 else f"Move {k}") for k in range(len(traj))],
            [{"name": f"{who} win %", "values": traj, "color": "#5E8254"},
             {"name": f"{ai_name.split(' ')[0]} win %", "values": [round(100 - v, 1) for v in traj], "color": "#D9531E", "dashed": True}],
            height=300, area=True, unit="%", ymin=0, ymax=100, notes=sd["notes"],
        )
    with c2:
        st.markdown(theme.H("""<div class="nb-card"><div class="nb-eyebrow o">Formal adversarial taxonomy</div>
        <div class="nb-h2">How each pick is scored</div>
        <div class="nb-step"><span class="n">+</span><span class="tx">OWN: belongs to your recipe (+10 progress)</span></div>
        <div class="nb-step"><span class="n">&#9940;</span><span class="tx">BLOCK: belongs to the opponent's recipe (+5 denial)</span></div>
        <div class="nb-step"><span class="n">&#9889;</span><span class="tx">SHARED: helps you and blocks them at once</span></div>
        <div class="nb-step"><span class="n">&#8226;</span><span class="tx">NEUTRAL: spends one of your 4 moves</span></div>
        <p class="nb-sub" style="margin-top:10px">Tie-break order: instant 3/3 win &rarr; most recipe items &rarr; most blocks &rarr; draw.</p></div>"""),
            unsafe_allow_html=True)
