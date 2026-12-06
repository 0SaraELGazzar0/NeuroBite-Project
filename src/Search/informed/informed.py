import os
import sys

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from Data.data import DISH_RAW_REQUIREMENTS, GOAL_DISHES, RULES

try:
    from .heuristic import heuristic, make_heuristic
    from .metrics import compare_algorithms
    from .search_core import best_first_search
except ImportError:
    from heuristic import heuristic, make_heuristic
    from metrics import compare_algorithms
    from search_core import best_first_search

__all__ = [
    "uniform_cost_search",
    "a_star_search",
    "heuristic",
    "make_heuristic",
    "compare_algorithms",
]


def uniform_cost_search(start_ingredients, rules=RULES, goals=GOAL_DISHES, *, draw_graph=True):
    return best_first_search(start_ingredients, rules, goals, "UCS", None, draw_graph)


def a_star_search(start_ingredients, rules=RULES, goals=GOAL_DISHES, *, draw_graph=True):
    return best_first_search(start_ingredients, rules, goals, "A*", make_heuristic, draw_graph)


if __name__ == "__main__":
    dishes = list(DISH_RAW_REQUIREMENTS.keys())[:3]
    fridge = sorted({item for d in dishes for item in DISH_RAW_REQUIREMENTS[d]})

    ucs_out = uniform_cost_search(fridge)
    astar_out = a_star_search(fridge)
    diff = compare_algorithms(ucs_out, astar_out)

    print("Fridge:", fridge)
    print(
        f"UCS -> {ucs_out['goal_dish']} | Cost: {ucs_out['total_cost']}m | "
        f"Explored: {ucs_out['nodes_explored']} | Generated: {ucs_out['nodes_generated']} | "
        f"Mem: {ucs_out['peak_memory_kb']} KB"
    )
    print(
        f"A*  -> {astar_out['goal_dish']} | Cost: {astar_out['total_cost']}m | "
        f"Explored: {astar_out['nodes_explored']} | Generated: {astar_out['nodes_generated']} | "
        f"Mem: {astar_out['peak_memory_kb']} KB"
    )
    print("Comparison:", diff)