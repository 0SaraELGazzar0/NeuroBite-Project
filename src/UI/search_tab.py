"""
Tab 2 - Search Relay  (design: BFS/DFS, UCS and A* screens).

Flow requested by the team:
    1. ingredients come from the Virtual Fridge tab,
    2. the user picks ONE algorithm (DFS / BFS / DLS / UCS / A*),
    3. only that algorithm runs and its result + interactive Graphviz tree appear.

Every algorithm is a teammate function; see services.run_algorithm for the mapping.
"""
import streamlit as st

from src.UI import assets, theme
from src.UI.fridge_tab import go_to
from src.UI.graph_widget import render_graph
from src.UI.services import ALGO_INFO, ALGO_ORDER, meal_info, run_algorithm


def need_fridge(min_items=2):
    """Shared guard: show a friendly card + button when the fridge is too empty."""
    fridge = st.session_state.get("fridge", [])
    if len(fridge) >= min_items:
        return fridge
    theme.md(f"""
    <div class="nb-card" style="margin:10px 0"><div class="nb-eyebrow o">Fridge is empty</div>
    <div class="nb-h2">Stock your fridge first</div>
    <p class="nb-sub">The search algorithms need at least {min_items} ingredients to work with.</p></div>""")
    st.button("Go to Virtual Fridge", key=f"need_fridge_{st.session_state.get('nav')}",
              type="primary", on_click=go_to, args=("Virtual Fridge",))
    return None


def chips_for(fridge):
    return "".join(theme.chip(assets.pretty(i), "s") for i in fridge)


def dish_card(dish, steps, cost):
    """Outcome card: dish, nutrition, ordered cooking steps (design: 'Synthesized recipe')."""
    meal = meal_info(dish)
    nutri = ""
    needs = ""
    if meal:
        nutri = (
            theme.chip(f"{meal['calories']} kcal", "o") + theme.chip(f"{meal['protein']} g protein", "a")
            + theme.chip(f"{meal['price']} EGP", "s") + theme.chip(meal["type"].capitalize())
        )
        needs = "".join(theme.chip(assets.pretty(i)) for i in meal["requires"])
    step_html = "".join(
        f'<div class="nb-step"><span class="n">{i}</span><span class="tx">{theme.esc(s)}</span></div>'
        for i, s in enumerate(steps, 1)
    ) or '<p class="nb-sub">The fridge already contains a finished dish - no cooking needed.</p>'

    c1, c2 = st.columns([1, 1.2], gap="large")
    with c1:
        st.markdown(theme.H(f"""
        <div class="nb-card"><span class="nb-chip s">Discovered dish</span>
        <div style="font-size:56px;margin:10px 0 0">{assets.MEAL_TYPE_ICON.get(meal['type'], '') if meal else ''}</div>
        <div class="nb-h2" style="font-size:30px">{theme.esc(dish)}</div>
        <p class="nb-sub">Total preparation time: <b>{cost} min</b></p>{nutri}
        <div class="nb-eyebrow" style="margin:12px 0 6px">Raw ingredients</div>{needs}</div>"""),
            unsafe_allow_html=True)
    with c2:
        st.markdown(theme.H(f"""
        <div class="nb-card"><div class="nb-eyebrow">Execution path</div>
        <div class="nb-h2">Cooking steps, in order</div>{step_html}</div>"""),
            unsafe_allow_html=True)


def result_panel(res, algo, depth=None, key="main"):
    """Everything shown after a run: stat cards, dish, interactive tree."""
    solved = res.get("goal_dish") is not None
    info = ALGO_INFO[algo]

    cost = res.get("total_cost")
    theme.stat_grid([
        theme.stat_card("Nodes explored", res.get("nodes_explored", 0),
                        f"{res.get('nodes_generated', 0)} generated \u00b7 max frontier {res.get('max_frontier', 0)}", "orange"),
        theme.stat_card("Runtime", res.get("time_ms", 0), f"peak memory {res.get('peak_memory_kb', 0)} KB", "amber", "ms"),
        theme.stat_card("Total cooking cost", cost if cost is not None else "\u2014",
                        "minimum minutes found" if solved and algo in ("UCS", "A*") else "minutes along the found path",
                        "sage", "min" if cost is not None else ""),
        theme.stat_card("Outcome", res.get("goal_dish") or "No dish",
                        f"{res.get('path_length', 0)} preparation step(s)" if solved else "nothing reachable", "white"),
    ])

    if not solved:
        status = res.get("status")
        if algo == "DLS" and status == "cutoff":
            msg = (f"<b>Cutoff.</b> No dish can be finished within {depth} step(s), but deeper states exist. "
                   "Increase the step limit and run again.")
        else:
            msg = ("<b>No dish can be cooked</b> from this fridge. Add more ingredients "
                   "(for example eggs + oil + cheese make an omelette) and try again.")
        st.markdown(theme.H(f'<div class="nb-note o">{msg}</div>'), unsafe_allow_html=True)
    else:
        dish_card(res["goal_dish"], res["steps"], cost)

    st.write("")
    h1, h2 = st.columns([3, 1.4])
    with h1:
        theme.md(f"""<div class="nb-eyebrow">Live search tree</div>
        <div class="nb-h2">{theme.esc(info['title'])}: state-space expansion</div>
        <p class="nb-sub">Green = winning recipe path, white = explored branches. Hover a node to follow its
        branches, click it for details, drag and scroll to explore.</p>""")
    with h2:
        layout = st.radio("Tree layout", ["Left \u2192 Right", "Top \u2193 Down"], horizontal=True,
                          key=f"layout_{key}", label_visibility="collapsed")
    render_graph(res.get("graphviz_chart"), height=680, title=f"{algo}_search_tree",
                 rankdir="LR" if layout.startswith("Left") else "TB")

    with st.expander("Raw tree edges (parent \u2192 child, action)"):
        edges = res.get("tree_edges") or []
        st.caption(f"{len(edges)} edges recorded by the algorithm")
        st.dataframe([{"parent": p, "child": c, "action": a} for p, c, a in edges], hide_index=True)


def render():
    theme.page_header(
        "Stage 02 \u2022 Search relay",
        "Pick an algorithm, then cook the state space",
        "The ingredients you chose are the start state. Choose how the agent searches for a dish: "
        "blind (DFS, BFS, DLS) or informed (UCS, A*).",
    )
    fridge = need_fridge()
    if not fridge:
        return

    theme.md(f'<div class="nb-eyebrow" style="margin-bottom:6px">Your fridge ({len(fridge)})</div>{chips_for(fridge)}')

    theme.md('<div class="nb-eyebrow" style="margin:10px 0 6px">Algorithm</div>')
    algo = st.radio("Algorithm", ALGO_ORDER, horizontal=True, key="algo_pick", label_visibility="collapsed")
    info = ALGO_INFO[algo]
    st.markdown(theme.H(f"""
    <div class="nb-card sand" style="margin:8px 0 12px"><div class="nb-eyebrow o">{theme.esc(info['kind'])}</div>
    <div class="nb-h2">{theme.esc(info['title'])}</div>
    <p class="nb-sub" style="margin-bottom:8px">{theme.esc(info['promise'])}</p>
    {theme.chip('Frontier: ' + info['structure'], 'k')}{theme.chip('Rule: ' + info['formula'], 'a')}{theme.chip('Space: ' + info['space'])}
    </div>"""), unsafe_allow_html=True)

    depth = 3
    if algo == "DLS":
        depth = st.slider("Step limit (maximum preparation steps)", 1, 8, 3, key="dls_limit")

    if st.button(f"Run {algo} on my fridge", key="run_search", type="primary"):
        with st.spinner(f"Running {algo}..."):
            st.session_state["search_run"] = {
                "algo": algo, "fridge": tuple(fridge), "depth": depth,
                "result": run_algorithm(algo, fridge, depth),
            }

    run = st.session_state.get("search_run")
    if not run:
        theme.md('<div class="nb-note" style="margin-top:12px">Press <b>Run</b> to start the search. '
                 'Only the algorithm you selected is executed.</div>')
        return

    if run["fridge"] != tuple(fridge):
        st.warning("These results belong to a previous fridge. Press Run again to refresh them.")
    if run["algo"] != algo:
        st.caption(f"Showing the last result ({run['algo']}). Press Run to execute {algo}.")

    st.divider()
    result_panel(run["result"], run["algo"], run["depth"], key="main")
