"""
uninformed.py  --  AI Smart Kitchen & MasterChef  (Owner: Squad 1, Task C)
==========================================================================
Implements three uninformed search algorithms on the Smart Fridge state space:

    DFS  - Depth-First Search   : explores as deep as possible along each branch.
    BFS  - Breadth-First Search : finds the dish reachable in the fewest rule steps.
    DLS  - Depth-Limited Search : like DFS but stops at a user-chosen depth limit.

Public API (must not change - app.py depends on this exact signature):

    run_search(initial_ingredients, algorithm, depth_limit=3) -> dict

Return dict keys:
    "goal_dish"      : str   - Final dish name, or None if unreachable.
    "steps"          : list  - Ordered list of action strings (rule.action).
    "total_cost"     : int   - Sum of rule costs along the solution path (minutes).
    "nodes_explored" : int   - Number of states expanded during the search.
    "time_ms"        : float - Wall-clock execution time in milliseconds.
    "tree_edges"     : list  - [(parent_label, child_label, action), ...] for Graphviz.

State model (from data.py):
    - A STATE is a frozenset of item names.
    - A RULE is applicable when all its inputs are in the state.
    - Applying a rule consumes its inputs and adds its output.
    - A GOAL state contains any item from GOAL_DISHES.
"""

import sys
import os
import time
from collections import deque

# ---------------------------------------------------------------------------
# Resolve import path so this file works whether run directly or imported
# from app.py (which lives two levels up).
# ---------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA_DIR = os.path.join(_HERE, "..", "..", "Data")
if _DATA_DIR not in sys.path:
    sys.path.insert(0, _DATA_DIR)

from data import (
    to_state,
    get_applicable_rules,
    apply_rule,
    is_goal,
    get_goal_dishes_in_state,
)

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _state_label(state: frozenset) -> str:
    """Human-readable label for a state (sorted items joined by ' + ')."""
    return " + ".join(sorted(state))


def _build_result(goal_dish, steps, total_cost, nodes_explored, time_ms, tree_edges):
    """Package return values into the standard dict."""
    return {
        "goal_dish":      goal_dish,
        "steps":          steps,
        "total_cost":     total_cost,
        "nodes_explored": nodes_explored,
        "time_ms":        time_ms,
        "tree_edges":     tree_edges,
    }


def _empty_result(nodes_explored, time_ms, tree_edges):
    """Return dict for a failed search (no reachable dish)."""
    return _build_result(None, [], 0, nodes_explored, time_ms, tree_edges)


def _reconstruct_path(came_from, goal_state):
    """
    Walk back through came_from to reconstruct the solution path.

    came_from maps: state -> (parent_state, rule_applied)

    Returns:
        steps      - ordered list of action strings
        total_cost - sum of rule costs
    """
    steps, total_cost = [], 0
    state = goal_state
    while came_from[state] is not None:
        parent, rule = came_from[state]
        steps.append(rule["action"])
        total_cost += rule["cost"]
        state = parent
    steps.reverse()
    return steps, total_cost


# ---------------------------------------------------------------------------
# DFS  (iterative, with visited set to avoid cycles)
# ---------------------------------------------------------------------------

def _dfs(initial_state: frozenset):
    """
    Depth-First Search.

    Explores as deep as possible along each branch before backtracking.
    Returns the FIRST goal found (not necessarily the shortest path).

    Uses an explicit stack to avoid Python recursion limits.
    Visited set prevents revisiting states.
    """
    start_time = time.perf_counter()

    came_from = {initial_state: None}   # state -> (parent, rule) or None for root
    stack = [initial_state]             # LIFO stack of frontier states
    visited = {initial_state}
    nodes_explored = 0
    tree_edges = []

    while stack:
        state = stack.pop()
        nodes_explored += 1

        if is_goal(state):
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost = _reconstruct_path(came_from, state)
            elapsed = (time.perf_counter() - start_time) * 1000
            return _build_result(goal_dish, steps, total_cost, nodes_explored, elapsed, tree_edges)

        parent_label = _state_label(state)
        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            if child not in visited:
                visited.add(child)
                came_from[child] = (state, rule)
                stack.append(child)
                tree_edges.append((parent_label, _state_label(child), rule["action"]))

    elapsed = (time.perf_counter() - start_time) * 1000
    return _empty_result(nodes_explored, elapsed, tree_edges)


# ---------------------------------------------------------------------------
# BFS  (iterative, with visited set)
# ---------------------------------------------------------------------------

def _bfs(initial_state: frozenset):
    """
    Breadth-First Search.

    Expands states level by level. Guarantees the dish reachable in the
    FEWEST preparation steps (not minimum cost — that's UCS's job).

    Uses a deque for O(1) popleft.
    """
    start_time = time.perf_counter()

    came_from = {initial_state: None}
    queue = deque([initial_state])
    visited = {initial_state}
    nodes_explored = 0
    tree_edges = []

    while queue:
        state = queue.popleft()
        nodes_explored += 1

        if is_goal(state):
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost = _reconstruct_path(came_from, state)
            elapsed = (time.perf_counter() - start_time) * 1000
            return _build_result(goal_dish, steps, total_cost, nodes_explored, elapsed, tree_edges)

        parent_label = _state_label(state)
        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            if child not in visited:
                visited.add(child)
                came_from[child] = (state, rule)
                queue.append(child)
                tree_edges.append((parent_label, _state_label(child), rule["action"]))

    elapsed = (time.perf_counter() - start_time) * 1000
    return _empty_result(nodes_explored, elapsed, tree_edges)


# ---------------------------------------------------------------------------
# DLS  (iterative DFS limited to `depth_limit` rule applications)
# ---------------------------------------------------------------------------

def _dls(initial_state: frozenset, depth_limit: int):
    """
    Depth-Limited Search.

    Identical to DFS but stops expanding a branch once `depth_limit`
    rule applications have been made. Useful when the user is short on
    time and wants a dish achievable in at most N steps.

    Implementation uses iterative DFS with a depth counter per node
    to avoid Python recursion-depth issues with large limits.

    FIX (visited → best_depth):
    A plain visited set caused a subtle bug — if State X was first reached
    via a long 3-step detour (marked at depth=3), a later 1-step shortcut
    to X was silently skipped even though reaching X at depth=1 leaves
    budget to finish the dish. We now store the shallowest depth at which
    each state was seen and re-expand it whenever a cheaper path is found.
    """
    start_time = time.perf_counter()

    came_from = {initial_state: None}
    # Stack items: (state, current_depth)
    stack = [(initial_state, 0)]
    # best_depth[state] = shallowest depth at which this state was pushed.
    # Re-expand the state if we find a path that reaches it at a shallower depth.
    best_depth = {initial_state: 0}
    nodes_explored = 0
    tree_edges = []
    seen_edges = set()

    while stack:
        state, depth = stack.pop()
        if depth > best_depth[state]:
            continue
        nodes_explored += 1

        if is_goal(state):
            goal_dish = get_goal_dishes_in_state(state)[0]
            steps, total_cost = _reconstruct_path(came_from, state)
            elapsed = (time.perf_counter() - start_time) * 1000
            return _build_result(goal_dish, steps, total_cost, nodes_explored, elapsed, tree_edges)

        if depth >= depth_limit:
            # At the limit — do not expand further
            continue

        parent_label = _state_label(state)
        for rule in get_applicable_rules(state):
            child = apply_rule(state, rule)
            child_depth = depth + 1
            # Allow expansion if: never seen before, OR reached via a shallower path
            if child not in best_depth or child_depth < best_depth[child]:
                best_depth[child] = child_depth
                came_from[child] = (state, rule)
                stack.append((child, child_depth))
                edge = (parent_label, _state_label(child), rule["action"])
                if edge not in seen_edges:
                    seen_edges.add(edge)
                    tree_edges.append(edge)

    elapsed = (time.perf_counter() - start_time) * 1000
    return _empty_result(nodes_explored, elapsed, tree_edges)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def run_search(initial_ingredients: list, algorithm: str, depth_limit: int = 3) -> dict:
    """
    Run an uninformed search algorithm on the Smart Fridge state space.

    Parameters
    ----------
    initial_ingredients : list of str
        Raw ingredient names the user has ticked in the fridge (e.g. ["flour", "water", "eggs"]).
        Unrecognised names are silently ignored (safe for UI partial selections).
    algorithm : str
        One of "DFS", "BFS", "DLS" (case-insensitive).
    depth_limit : int, optional
        Maximum number of rule applications for DLS (ignored by DFS and BFS). Default = 3.

    Returns
    -------
    dict with keys:
        goal_dish      (str | None)  : Final dish name, or None if unreachable.
        steps          (list[str])   : Ordered preparation actions.
        total_cost     (int)         : Total preparation time in minutes.
        nodes_explored (int)         : States expanded during search.
        time_ms        (float)       : Execution time in milliseconds.
        tree_edges     (list)        : [(parent_label, child_label, action), ...] for Graphviz.

    Raises
    ------
    ValueError : If `algorithm` is not one of the three supported values.
    """
    algo = algorithm.strip().upper()
    initial_state = to_state(initial_ingredients)

    # Edge case: empty ingredient list
    if not initial_ingredients:
        return _empty_result(0, 0.0, [])

    # Early exit: initial state is somehow already a goal (shouldn't happen in practice)
    if is_goal(initial_state):
        dish = get_goal_dishes_in_state(initial_state)[0]
        return _build_result(dish, [], 0, 0, 0.0, [])

    if algo == "DFS":
        return _dfs(initial_state)
    elif algo == "BFS":
        return _bfs(initial_state)
    elif algo == "DLS":
        if depth_limit < 1:
            raise ValueError(f"depth_limit must be >= 1, got {depth_limit}")
        return _dls(initial_state, depth_limit)
    else:
        raise ValueError(
            f"Unknown algorithm '{algorithm}'. Choose from: 'DFS', 'BFS', 'DLS'."
        )


# ---------------------------------------------------------------------------
# Quick self-test  -->  run:  python uninformed.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_cases = [
        # (description, ingredients, algorithm, depth_limit)
        ("Pizza ingredients → DFS",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DFS", 3),
        ("Pizza ingredients → BFS",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "BFS", 3),
        ("Pizza ingredients → DLS3", ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DLS", 3),
        ("Omelette → BFS",           ["eggs", "oil", "cheese"],                               "BFS", 3),
        ("Chicken Rice → DFS",       ["chicken", "oil", "rice", "water"],                     "DFS", 3),
        ("No dish possible → DFS",   ["water", "oil"],                                        "DFS", 3),
        ("DLS depth=1 too shallow",  ["flour", "water", "oil", "tomato", "garlic", "cheese"], "DLS", 1),
    ]

    for desc, ings, algo, dlim in test_cases:
        result = run_search(ings, algo, depth_limit=dlim)
        print(f"\n{'='*60}")
        print(f"  {desc}")
        print(f"  Ingredients : {ings}")
        print(f"  Algorithm   : {algo}" + (f" (limit={dlim})" if algo == "DLS" else ""))
        print(f"  goal_dish   : {result['goal_dish']}")
        print(f"  steps       : {result['steps']}")
        print(f"  total_cost  : {result['total_cost']} min")
        print(f"  nodes_expl  : {result['nodes_explored']}")
        print(f"  time_ms     : {result['time_ms']:.3f} ms")
        print(f"  tree_edges  : {len(result['tree_edges'])} edges")
