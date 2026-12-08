"""
Tab 5 - Smart Diet Planner  (design: 'Smart Diet Planner: Genetic Algorithm').

Calls Squad 4's run_genetic_algorithm(); we only pass the sliders in and draw
the answer (3 meal cards + interactive convergence curve).
"""
import streamlit as st

from src.Diet.GeneticAlgo.geneticEngine import run_genetic_algorithm
from src.UI import assets, theme
from src.UI.charts import render_line_chart

PHASES = {"breakfast": "Phase 01 \u2022 Breakfast", "lunch": "Phase 02 \u2022 Lunch", "dinner": "Phase 03 \u2022 Dinner"}


def _meal_card(meal):
    needs = ", ".join(assets.pretty(i) for i in meal["requires"])
    return theme.H(f"""
    <div class="nb-meal"><div class="top"><span class="ph">{PHASES.get(meal['type'], meal['type'])}</span>
      {assets.MEAL_TYPE_ICON.get(meal['type'], '')}</div>
      <div class="bd"><h3>{theme.esc(meal['name'])}</h3><p>Made from {theme.esc(needs)}.</p>
      {theme.chip(str(meal['calories']) + ' kcal', 'o')}{theme.chip(str(meal['protein']) + ' g protein', 'a')}{theme.chip(str(meal['price']) + ' EGP', 's')}
      </div></div>""")


def render():
    theme.page_header(
        "Biochemical synthesis module",
        "Smart Diet Planner: Genetic Algorithm",
        "Evolves a daily 3-meal plan (breakfast, lunch, dinner) that converges on your calorie, "
        "protein and budget targets across generations.",
    )

    left, right = st.columns([1, 1.9], gap="large")
    with left:
        theme.md('<div class="nb-eyebrow">Parameters</div><div class="nb-h2">Target constraints</div>')
        cal = st.slider("Daily calories (kcal)", 1200, 3500, 2050, step=50, key="diet_cal")
        prot = st.slider("Target protein (g)", 40, 220, 115, step=5, key="diet_prot")
        budget = st.slider("Maximum daily budget (EGP)", 80, 300, 160, step=5, key="diet_budget")
        with st.expander("Advanced genetic settings"):
            pop = st.slider("Population size", 10, 250, 50, key="ga_pop")
            gens = st.slider("Generations", 10, 200, 100, key="ga_gens")
            cx = st.slider("Crossover rate", 0.0, 1.0, 0.8, 0.05, key="ga_cx")
            mut = st.slider("Mutation rate", 0.0, 1.0, 0.1, 0.01, key="ga_mut")
            elite = st.slider("Elite size", 1, 10, 2, key="ga_elite")
            tour = st.slider("Tournament size", 1, 10, 3, key="ga_tour")
        go = st.button("Evolve diet plan (run genetic algorithm)", key="run_ga", type="primary")
        theme.md(f'<div style="display:flex;justify-content:space-between;font-size:12.5px;color:var(--faint)">'
                 f'<span>Population: {pop}</span><span>Mutation rate: {mut:.0%}</span></div>')

    if go:
        if elite >= pop:
            st.error("Elite size must be smaller than the population size.")
        else:
            with st.spinner("Evolving generations..."):
                res = run_genetic_algorithm(
                    target_calories=cal, target_protein=prot, max_budget=budget,
                    population_size=pop, generations=gens, crossover_rate=cx,
                    mutation_rate=mut, elite_size=elite, tournament_size=tour,
                )
            st.session_state["diet_run"] = {"res": res, "cal": cal, "prot": prot, "budget": budget}

    run = st.session_state.get("diet_run")
    with right:
        theme.md('<div class="nb-eyebrow">Algorithmic progress</div>')
        if not run:
            theme.md("""<div class="nb-card"><div class="nb-h2">Convergence trajectory</div>
            <p class="nb-sub">Set your targets and press <b>Evolve diet plan</b>. The fitness curve of the
            best chromosome in every generation will be drawn here.</p></div>""")
            return
        res = run["res"]
        hist = res["fitness_history"]
        theme.md(f'<div class="nb-h2">Convergence trajectory: generation 1 to {len(hist)}</div>')
        render_line_chart(
            list(range(1, len(hist) + 1)),
            [{"name": "Best fitness", "values": hist, "color": "#5E8254"}],
            height=300, area=True, percent=True, scale=100, ymax=1.0, xtitle="Generation", tipPrefix="Generation ",
        )

    totals = res["totals"]
    dc = totals["calories"] - run["cal"]
    dp = totals["protein"] - run["prot"]
    over = res["budget_exceeded_by"]
    st.write("")
    theme.stat_grid([
        theme.stat_card("Best fitness", f"{res['best_fitness'] * 100:.1f}%",
                        f"start {hist[0] * 100:.1f}% \u2192 end {hist[-1] * 100:.1f}%", "sage"),
        theme.stat_card("Calorie differential", f"{dc:+d}", f"{totals['calories']} kcal vs target {run['cal']}", "orange", "kcal"),
        theme.stat_card("Macro convergence", f"{totals['protein']}", f"target {run['prot']} g ({dp:+d} g)", "amber", "g protein"),
        theme.stat_card("Cumulative cost", totals["price"],
                        "within budget" if res["within_budget"] else f"over budget by {over} EGP", "white", "EGP"),
    ])
    if not res["within_budget"]:
        theme.md(f'<div class="nb-note o">The cheapest combination close to your nutrition targets still costs '
                 f'<b>{over} EGP</b> more than your budget. Raise the budget or relax calories/protein.</div>')

    theme.md('<div class="nb-eyebrow" style="margin:18px 0 4px">Evolutionary solution</div>'
             '<div class="nb-h2">Daily tri-meal composition</div>')
    cols = st.columns(3, gap="medium")
    for col, meal in zip(cols, res["best_chromosome"]):
        with col:
            st.markdown(_meal_card(meal), unsafe_allow_html=True)
