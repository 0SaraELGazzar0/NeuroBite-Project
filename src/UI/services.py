"""
UI service layer  (NO Streamlit import here, so it is easy to unit-test).

It only *calls* the teammates' modules and reshapes their results for the UI.
Nothing in src/Data, src/Search, src/Game or src/Diet is modified.

    Tab                 ->  teammate module used
    ------------------------------------------------------------------
    Virtual Fridge      ->  src.Data.data           (INGREDIENTS, MEALS)
    Search Relay        ->  src.Search.uninformed   (DFS / BFS / DLS)
                            src.Search.informed     (UCS / A*)
    Benchmark           ->  all five + compare_all_algorithms()
    Showdown Game       ->  src.Game.*              (Minimax / MCTS)
    Smart Diet          ->  src.Diet.GeneticAlgo    (run_genetic_algorithm)
"""
import random

from src.Data.data import (
    INGREDIENTS,
    MEALS,
    MEALS_BY_NAME,
    GOAL_DISHES,
)
from src.Search.uninformed.uninformed import run_search
from src.Search.informed.informed import uniform_cost_search, a_star_search
from src.Search.uninformed.metrics import compare_all_algorithms

ALGO_ORDER = ["DFS", "BFS", "DLS", "UCS", "A*"]

ALGO_INFO = {
    "DFS": {
        "title": "Depth-First Search",
        "kind": "Uninformed",
        "structure": "Stack (LIFO)",
        "promise": "Finds a reachable dish fast, but not necessarily the cheapest or shortest.",
        "space": "O(b x m)",
        "formula": "expand the deepest state first",
    },
    "BFS": {
        "title": "Breadth-First Search",
        "kind": "Uninformed",
        "structure": "Queue (FIFO)",
        "promise": "Guarantees the dish with the FEWEST preparation steps.",
        "space": "O(b^d)",
        "formula": "expand level by level",
    },
    "DLS": {
        "title": "Depth-Limited Search",
        "kind": "Uninformed",
        "structure": "Stack + depth cutoff",
        "promise": "Only searches within your step limit (great when you are short on time).",
        "space": "O(b x l)",
        "formula": "DFS that stops at depth l",
    },
    "UCS": {
        "title": "Uniform-Cost Search",
        "kind": "Informed (cost)",
        "structure": "Priority queue on g(n)",
        "promise": "Guarantees the lowest total cooking time (minutes).",
        "space": "O(b^(1 + C*/e))",
        "formula": "g(n) = total prep minutes so far",
    },
    "A*": {
        "title": "A* Search",
        "kind": "Informed (heuristic)",
        "structure": "Priority queue on f(n)",
        "promise": "Same optimal cost as UCS but opens far fewer nodes (admissible heuristic).",
        "space": "O(b^d)",
        "formula": "f(n) = g(n) + h(n)",
    },
}


# ----------------------------------------------------------------------
# Search
# ----------------------------------------------------------------------
def run_algorithm(algo, ingredients, depth_limit=3):
    """
    Run ONE algorithm on the selected fridge. Always returns the team's
    result dict (goal_dish, steps, total_cost, nodes_explored, time_ms,
    tree_edges, graphviz_chart, ...).
    """
    algo = str(algo).strip().upper()
    fridge = sorted(ingredients)

    if algo in ("DFS", "BFS", "DLS"):
        result = run_search(fridge, algo, depth_limit=int(depth_limit))
    elif algo == "UCS":
        result = uniform_cost_search(fridge)
    elif algo == "A*":
        result = a_star_search(fridge)
    else:
        raise ValueError(f"Unknown algorithm: {algo}")

    result.setdefault("algorithm", algo)
    return result


def run_all_algorithms(ingredients, depth_limit=3):
    """Run the five algorithms on the SAME fridge. Returns {algo: result}."""
    return {a: run_algorithm(a, ingredients, depth_limit) for a in ALGO_ORDER}


def benchmark_rows(results):
    """
    Table rows for the 5-algorithm comparison (design: Grand Finale).
    Adds a human verdict per row and flags the Pareto winner
    (optimal cost + fewest explored nodes).
    """
    summary = compare_all_algorithms(results)
    optimal = summary["optimal_cost"]
    winner = None

    solved_optimal = [
        r for r in summary["summary_table"]
        if r["solved"] and r["total_cost"] == optimal
    ]
    if solved_optimal:
        # fewest nodes wins; on a tie prefer the smarter algorithm, then speed
        prefer = {"A*": 0, "UCS": 1, "BFS": 2, "DLS": 3, "DFS": 4}
        winner = min(
            solved_optimal,
            key=lambda r: (
                r["nodes_explored"],
                prefer.get(r["algorithm"], 9),
                r["time_ms"],
            ),
        )["algorithm"]

    rows = []
    for r in summary["summary_table"]:
        row = dict(r)
        if not r["solved"]:
            verdict = "No dish found"
        elif r["total_cost"] == optimal:
            verdict = "Pareto winner" if r["algorithm"] == winner else "Optimal cost"
        else:
            extra = round((r["total_cost"] - optimal) / optimal * 100) if optimal else 0
            verdict = f"Sub-optimal (+{extra}%)"
        row["verdict"] = verdict
        row["is_winner"] = r["algorithm"] == winner
        rows.append(row)

    return {
        "rows": rows,
        "optimal_cost": optimal,
        "winner": winner,
        "least_nodes_algo": summary["least_nodes_algo"],
        "fastest_algo": summary["fastest_algo"],
    }


# ----------------------------------------------------------------------
# Fridge helpers
# ----------------------------------------------------------------------
def dish_feasibility(selected):
    """
    For every meal: how many of its raw ingredients are in the fridge.
    Sorted best-first. Used by the live 'Target Feasibility' panel.
    """
    have_set = set(selected)
    out = []
    for meal in MEALS:
        req = list(meal["requires"])
        have = [i for i in req if i in have_set]
        missing = [i for i in req if i not in have_set]
        out.append({
            "name": meal["name"],
            "type": meal["type"],
            "pct": round(100 * len(have) / len(req)),
            "have": have,
            "missing": missing,
            "ready": not missing,
        })
    out.sort(key=lambda d: (-d["pct"], len(d["missing"]), d["name"]))
    return out


def surprise_fridge(rng=random):
    """A random fridge that is guaranteed to contain one full dish."""
    meal = rng.choice(MEALS)
    picked = set(meal["requires"])
    extras = [i for i in INGREDIENTS if i not in picked]
    picked.update(rng.sample(extras, k=min(len(extras), rng.randint(0, 3))))
    return [i for i in INGREDIENTS if i in picked]


def meal_info(dish_name):
    """Nutrition card of a finished dish, or None."""
    return MEALS_BY_NAME.get(dish_name)


__all__ = [
    "ALGO_ORDER", "ALGO_INFO", "INGREDIENTS", "GOAL_DISHES",
    "run_algorithm", "run_all_algorithms", "benchmark_rows",
    "dish_feasibility", "surprise_fridge", "meal_info",
]
