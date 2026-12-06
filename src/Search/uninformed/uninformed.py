"""
uninformed.py  --  AI Smart Kitchen & MasterChef  (Owner: Squad 1, Task C)
==========================================================================
Implements three uninformed search algorithms on the Smart Fridge state space:

    DFS  - Depth-First Search   : explores as deep as possible along each branch.
    BFS  - Breadth-First Search : finds the dish reachable in the fewest rule steps.
    DLS  - Depth-Limited Search : like DFS but stops at a user-chosen depth limit.

Public API (must not change - app.py depends on this exact signature):

    run_search(initial_ingredients, algorithm, depth_limit=3) -> dict
"""

import sys
import os
from collections import deque

# ---------------------------------------------------------------------------
# Resolve import paths so this file works whether run directly or imported
# from app.py (which lives two levels up).
# ---------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
_DATA_DIR = os.path.join(_PROJECT_ROOT, "Data")

for _path in (_PROJECT_ROOT, _DATA_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from data import (
    to_state,
    get_applicable_rules,
    apply_rule,
    is_goal,
    get_goal_dishes_in_state,
)
from Search.uninformed.metrics import SearchTracker
from Search.uninformed.visualizer import build_search_tree, state_label


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _reconstruct_path(came_from, goal_state):
    """
    Walk back through came_from to reconstruct the solution path.

    came_from maps: state -> (parent_state, rule_applied)

    Returns:
        steps      - ordered list of action strings
        total_cost - sum of rule costs
        win_edges  - set of (parent_label, child_label) pairs along the solution path
    """
    steps, total_cost = [], 0
    win_edges = set()
    state = goal_state

    while came_from[state] is not None:
        parent, rule = came_from[state]
        steps.append(rule["action"])
        total_cost += rule["cost"]
        win_edges.add((state_label(parent), state_label(state)))
        state = parent

    steps.reverse()
    return steps, total_cost, win_edges


def _empty_tracked_result(algo: str, initial_state: frozenset = frozenset()):
    """Return a standardized empty result via SearchTracker for early exits."""
    tracker = SearchTracker(algo)
    start_lbl = state_label(initial_state) if initial_state else ""
    node_info = (
        {start_lbl: {"state": initial_state, "g": 0, "depth": 0}}
        if initial_state
        else {}
    )
    tracker.stop()
    chart = build_search_tree([], set(), start_lbl, None, node_info, algo)
    return tracker.build_result(None, [], 0, chart)


# ---------------------------------------------------------------------------
# DFS  (iterative, with visited set to avoid cycles)
# ---------------------------------------------------------------------------

def _dfs(initial_state: frozenset):
    """
    Depth-First Search.

    Explores as deep as possible along each branch before backtracking.
    Returns the FIRST goal found (not necessarily the shortest path).
    """
    tracker = SearchTracker("DFS")
    start_lbl = state_label(initial_state)
    node_info = {start_lbl: {"state": initial_state, "g": 0, "depth": 0}}

    came_from = {initial_state: None}
    stack = [initial_state]
    visited = {initial_state}

    while stack:
        tracker.update_frontier(len(stack))
        state = stack.pop()
        tracker.explored += 1
        curr_lbl = state_label(state)

        if is_goal(state):
            tracker.stop()
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost, win_edges = _reconstruct_path(came_from, state)
            chart = build_search_tree(
                tracker.edges[:150], win_edges, start_lbl, curr_lbl, node_info, "DFS"
            )
            return tracker.build_result(goal_dish, steps, total_cost, chart)

        curr_g = node_info[curr_lbl]["g"]
        curr_depth = node_info[curr_lbl]["depth"]

        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            if child not in visited:
                visited.add(child)
                came_from[child] = (state, rule)
                stack.append(child)

                tracker.generated += 1
                nxt_lbl = state_label(child)
                new_cost = curr_g + rule["cost"]
                new_depth = curr_depth + 1
                node_info[nxt_lbl] = {"state": child, "g": new_cost, "depth": new_depth}
                rule_label = f"{rule.get('name', rule['action'])} (+{rule['cost']}m)"
                tracker.add_edge(curr_lbl, nxt_lbl, rule_label)

    tracker.stop()
    chart = build_search_tree(
        tracker.edges[:150], set(), start_lbl, None, node_info, "DFS"
    )
    return tracker.build_result(None, [], 0, chart)


# ---------------------------------------------------------------------------
# BFS  (iterative, with visited set)
# ---------------------------------------------------------------------------

def _bfs(initial_state: frozenset):
    """
    Breadth-First Search.

    Expands states level by level. Guarantees the dish reachable in the
    FEWEST preparation steps (not minimum cost — that's UCS's job).
    """
    tracker = SearchTracker("BFS")
    start_lbl = state_label(initial_state)
    node_info = {start_lbl: {"state": initial_state, "g": 0, "depth": 0}}

    came_from = {initial_state: None}
    queue = deque([initial_state])
    visited = {initial_state}

    while queue:
        tracker.update_frontier(len(queue))
        state = queue.popleft()
        tracker.explored += 1
        curr_lbl = state_label(state)

        if is_goal(state):
            tracker.stop()
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost, win_edges = _reconstruct_path(came_from, state)
            chart = build_search_tree(
                tracker.edges[:150], win_edges, start_lbl, curr_lbl, node_info, "BFS"
            )
            return tracker.build_result(goal_dish, steps, total_cost, chart)

        curr_g = node_info[curr_lbl]["g"]
        curr_depth = node_info[curr_lbl]["depth"]

        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            if child not in visited:
                visited.add(child)
                came_from[child] = (state, rule)
                queue.append(child)

                tracker.generated += 1
                nxt_lbl = state_label(child)
                new_cost = curr_g + rule["cost"]
                new_depth = curr_depth + 1
                node_info[nxt_lbl] = {"state": child, "g": new_cost, "depth": new_depth}
                rule_label = f"{rule.get('name', rule['action'])} (+{rule['cost']}m)"
                tracker.add_edge(curr_lbl, nxt_lbl, rule_label)

    tracker.stop()
    chart = build_search_tree(
        tracker.edges[:150], set(), start_lbl, None, node_info, "BFS"
    )
    return tracker.build_result(None, [], 0, chart)


# ---------------------------------------------------------------------------
# DLS  (iterative DFS limited to `depth_limit` rule applications)
# ---------------------------------------------------------------------------

def _dls(initial_state: frozenset, depth_limit: int):
    """
    Depth-Limited Search.

    Identical to DFS but stops expanding a branch once `depth_limit`
    rule applications have been made. Uses `best_depth` so shallower
    shortcuts can re-expand states previously seen via deeper detours.
    """
    tracker = SearchTracker("DLS")
    start_lbl = state_label(initial_state)
    node_info = {start_lbl: {"state": initial_state, "g": 0, "depth": 0}}

    came_from = {initial_state: None}
    stack = [(initial_state, 0)]
    best_depth = {initial_state: 0}
    seen_edges = set()

    while stack:
        tracker.update_frontier(len(stack))
        state, depth = stack.pop()
        if depth > best_depth[state]:
            continue

        tracker.explored += 1
        curr_lbl = state_label(state)

        if is_goal(state):
            tracker.stop()
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost, win_edges = _reconstruct_path(came_from, state)
            chart = build_search_tree(
                tracker.edges[:150], win_edges, start_lbl, curr_lbl, node_info, "DLS"
            )
            return tracker.build_result(goal_dish, steps, total_cost, chart)

        if depth >= depth_limit:
            continue

        curr_g = node_info[curr_lbl]["g"]

        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            child_depth = depth + 1

            if child not in best_depth or child_depth < best_depth[child]:
                best_depth[child] = child_depth
                came_from[child] = (state, rule)
                stack.append((child, child_depth))

                tracker.generated += 1
                nxt_lbl = state_label(child)
                new_cost = curr_g + rule["cost"]
                node_info[nxt_lbl] = {
                    "state": child,
                    "g": new_cost,
                    "depth": child_depth,
                }
                rule_label = f"{rule.get('name', rule['action'])} (+{rule['cost']}m)"
                edge_key = (curr_lbl, nxt_lbl, rule_label)
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    tracker.add_edge(curr_lbl, nxt_lbl, rule_label)

    tracker.stop()
    chart = build_search_tree(
        tracker.edges[:150], set(), start_lbl, None, node_info, "DLS"
    )
    return tracker.build_result(None, [], 0, chart)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def run_search(initial_ingredients: list, algorithm: str, depth_limit: int = 3) -> dict:
    """
    Run an uninformed search algorithm on the Smart Fridge state space.
    """
    algo = algorithm.strip().upper()

    if algo not in {"DFS", "BFS", "DLS"}:
        raise ValueError(
            f"Unknown algorithm '{algorithm}'. Choose from: 'DFS', 'BFS', 'DLS'."
        )
    if algo == "DLS" and depth_limit < 1:
        raise ValueError(f"depth_limit must be >= 1, got {depth_limit}")

    initial_state = to_state(initial_ingredients)

    # Edge case: empty or unrecognized ingredient list
    if not initial_ingredients or not initial_state:
        return _empty_tracked_result(algo)

    # Early exit: initial state is already a goal
    if is_goal(initial_state):
        tracker = SearchTracker(algo)
        start_lbl = state_label(initial_state)
        node_info = {start_lbl: {"state": initial_state, "g": 0, "depth": 0}}
        dish = get_goal_dishes_in_state(initial_state)[0]
        tracker.stop()
        chart = build_search_tree([], set(), start_lbl, start_lbl, node_info, algo)
        return tracker.build_result(dish, [], 0, chart)

    if algo == "DFS":
        return _dfs(initial_state)
    elif algo == "BFS":
        return _bfs(initial_state)
    else:
        return _dls(initial_state, depth_limit)


# ---------------------------------------------------------------------------
# Quick self-test  -->  run:  python uninformed.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_cases = [
        ("Pizza ingredients -> DFS",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DFS", 3),
        ("Pizza ingredients -> BFS",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "BFS", 3),
        ("Pizza ingredients -> DLS3", ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DLS", 3),
        ("Omelette -> BFS",           ["eggs", "oil", "cheese"],                               "BFS", 3),
        ("Chicken Rice -> DFS",       ["chicken", "oil", "rice", "water"],                     "DFS", 3),
        ("No dish possible -> DFS",   ["water", "oil"],                                        "DFS", 3),
        ("DLS depth=1 too shallow",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DLS", 1),
    ]

    for desc, ings, algo, dlim in test_cases:
        result = run_search(ings, algo, depth_limit=dlim)
        print(f"\n{'='*60}")
        print(f"  {desc}")
        print(f"  Ingredients : {ings}")
        print(f"  Algorithm   : {algo}" + (f" (limit={dlim})" if algo == "DLS" else ""))
        for k, v in result.items():
            if k != "chart":
                print(f"  {k:<14}: {v}")