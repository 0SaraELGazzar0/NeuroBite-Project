"""
Tab 3 - Benchmark  (design: 'MasterChef Grand Finale' + 'BFS vs DFS').

Runs ALL five algorithms on the SAME fridge and compares them side by side
(execution time, expanded nodes, cost) as the project brief requires.
"""
import json

import streamlit as st

from src.UI import theme
from src.UI.fridge_tab import go_to
from src.UI.graph_widget import render_graph
from src.UI.search_tab import chips_for, dish_card, need_fridge
from src.UI.services import ALGO_INFO, ALGO_ORDER, benchmark_rows, run_all_algorithms

DASH = "\u2014"
TONE = {"DFS": "#D9531E", "BFS": "#E8972C", "DLS": "#6E7D77", "UCS": "#5E8254", "A*": "#183029"}


def _table(rows):
    body = []
    for r in rows:
        info = ALGO_INFO[r["algorithm"]]
        verdict = r["verdict"]
        cls = "good" if verdict in ("Pareto winner", "Optimal cost") else ("bad" if "Sub" in verdict or "No dish" in verdict else "")
        cost = f"{r['total_cost']} min" if r["total_cost"] is not None else DASH
        body.append(f"""
        <tr class="{'win' if r['is_winner'] else ''}">
          <td><b>{theme.esc(r['algorithm'])}</b><small>{theme.esc(info['title'])}</small></td>
          <td>{theme.esc(r['goal_dish'] or DASH)}</td>
          <td>{r['path_length'] if r['solved'] else DASH}</td>
          <td>{cost}</td>
          <td>{r['nodes_explored']}<small>{r['nodes_generated']} generated</small></td>
          <td>{r['time_ms']} ms<small>{r['peak_memory_kb']} KB</small></td>
          <td class="{cls}">{theme.esc(verdict)}</td></tr>""")
    return theme.H(f"""
    <div class="nb-scroll"><table class="nb-table"><thead><tr>
    <th>Algorithm</th><th>Dish reached</th><th>Steps</th><th>Cost g(n)</th><th>Nodes explored</th><th>Latency</th><th>Verdict</th>
    </tr></thead><tbody>{''.join(body)}</tbody></table></div>""")


def _bars(rows, field, unit):
    vals = [r[field] or 0 for r in rows]
    top = max(vals) or 1
    out = []
    for r, v in zip(rows, vals):
        out.append(
            f'<div class="nb-row"><span class="a">{theme.esc(r["algorithm"])}</span>'
            f'<span class="b"><i style="width:{max(3, v / top * 100):.0f}%;background:{TONE[r["algorithm"]]}"></i></span>'
            f'<span class="c">{v} {unit}</span></div>')
    return "".join(out)


def render():
    theme.page_header(
        "Stage 06 \u2022 Benchmark",
        "Five algorithms, one fridge",
        "Run DFS, BFS, DLS, UCS and A* on exactly the same ingredients and compare cost, "
        "explored nodes and runtime.",
    )
    fridge = need_fridge()
    if not fridge:
        return

    theme.md(f'<div class="nb-eyebrow" style="margin-bottom:6px">Your fridge ({len(fridge)})</div>{chips_for(fridge)}')
    c1, c2 = st.columns([1, 1.4])
    with c1:
        depth = st.slider("DLS step limit", 1, 8, 3, key="bench_depth")
    with c2:
        st.write("")
        st.write("")
        run = st.button("Run all 5 algorithms", key="run_bench", type="primary")

    if run:
        with st.spinner("Running DFS, BFS, DLS, UCS and A* ..."):
            results = run_all_algorithms(fridge, depth)
            st.session_state["bench"] = {
                "fridge": tuple(fridge), "depth": depth,
                "results": results, "summary": benchmark_rows(results),
            }

    bench = st.session_state.get("bench")
    if not bench:
        theme.md('<div class="nb-note" style="margin-top:12px">Press <b>Run all 5 algorithms</b> to build the comparison.</div>')
        return
    if bench["fridge"] != tuple(fridge):
        st.warning("This benchmark was run on a previous fridge. Press the button again to refresh it.")

    summary, results = bench["summary"], bench["results"]
    rows = summary["rows"]
    winner = summary["winner"]

    st.divider()
    if winner:
        w = results[winner]
        theme.md(f"""
        <div class="nb-note s" style="margin-bottom:14px"><b>{theme.esc(winner)}</b> is the Pareto winner: optimal cost
        <b>{summary['optimal_cost']} min</b> with the fewest explored nodes
        (<b>{w['nodes_explored']}</b>) in <b>{w['time_ms']} ms</b>.</div>""")
        dish_card(w["goal_dish"], w["steps"], w["total_cost"])
    else:
        theme.md('<div class="nb-note o"><b>No algorithm found a dish.</b> Add more ingredients and run again.</div>')

    theme.md('<div class="nb-eyebrow" style="margin:22px 0 6px">Search paradigm audit</div>'
             '<div class="nb-h2">5-algorithm comparative benchmark</div>')
    st.markdown(_table(rows), unsafe_allow_html=True)

    st.write("")
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown(theme.H(f"""<div class="nb-card"><div class="nb-h2">Computational thrift</div>
        <p class="nb-sub">Nodes explored until a dish was found (less is better).</p>{_bars(rows, 'nodes_explored', 'nodes')}</div>"""),
            unsafe_allow_html=True)
    with b:
        st.markdown(theme.H(f"""<div class="nb-card"><div class="nb-h2">Latency</div>
        <p class="nb-sub">Execution time per algorithm.</p>{_bars(rows, 'time_ms', 'ms')}</div>"""),
            unsafe_allow_html=True)

    theme.md('<div class="nb-eyebrow" style="margin:22px 0 6px">Side by side</div>'
             '<div class="nb-h2">Compare two search trees</div>'
             '<p class="nb-sub">Pick any two algorithms (try BFS vs DFS).</p>')
    s1, s2 = st.columns(2, gap="large")
    with s1:
        left = st.selectbox("Left tree", ALGO_ORDER, index=1, key="cmp_left")
        render_graph(results[left].get("graphviz_chart"), height=520, title=f"{left}_tree", rankdir="TB")
    with s2:
        right = st.selectbox("Right tree", ALGO_ORDER, index=0, key="cmp_right")
        render_graph(results[right].get("graphviz_chart"), height=520, title=f"{right}_tree", rankdir="TB")

    st.write("")
    export = [
        {k: v for k, v in r.items() if k not in ("is_winner",)} for r in rows
    ]
    x1, x2, x3 = st.columns([1, 1, 1.4])
    with x1:
        st.button("Restock fridge & re-run", key="bench_restock", on_click=go_to, args=("Virtual Fridge",))
    with x2:
        st.download_button("Export benchmark (JSON)", data=json.dumps(
            {"fridge": list(bench["fridge"]), "dls_limit": bench["depth"], "results": export}, indent=2),
            file_name="neurobite_benchmark.json", mime="application/json", key="bench_dl")
    with x3:
        st.button("Test the adversarial showdown  \u2192", key="bench_next", type="primary",
                  on_click=go_to, args=("Showdown Game",))
