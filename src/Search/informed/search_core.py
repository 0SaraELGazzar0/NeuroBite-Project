import heapq
from itertools import count

from src.Data.data import apply_rule
from src.Search.validation import validate_search_state
from src.Search.informed.metrics import SearchTracker
from src.Search.informed.visualizer import build_search_tree, state_label

INF = float("inf")
MAX_GRAPH_EDGES = 150


def _edge_name(rule):
    label = rule.get("name") or rule["output"]
    return f"{label} (+{rule['cost']}m)"


def _graph_edges(all_edges, win_edges, limit=MAX_GRAPH_EDGES):
    win_pairs = {(u, v) for u, v, _ in win_edges}
    seen, others = set(win_pairs), []

    for u, v, name in all_edges:
        if (u, v) not in seen:
            seen.add((u, v))
            others.append((u, v, name))

            if len(others) >= limit:
                break

    return list(win_edges) + others


def best_first_search(
    start_ingredients,
    rules,
    goals,
    algo,
    h_builder=None,
    draw_graph=True
):
    rules = list(rules)
    for r in rules:
        if r.get("cost", 0) < 0:
            raise ValueError(
                f"Negative cost is not supported in {algo}: {r}"
            )

    goals = frozenset(goals)

    start = validate_search_state(
        start_ingredients,
        rules=rules,
        goals=goals
    )

    tracker = SearchTracker(algo)
    h = h_builder(rules, goals) if h_builder else (lambda state: 0)

    start_lbl = state_label(start)
    tie = count()

    h0 = h(start)

    node_info = {
        start_lbl: {
            "state": start,
            "g": 0,
            "h": h0,
            "f": h0
        }
    }

    best_g = {start: 0}
    parent = {}

    pq = [] if h0 == INF else [
        (h0, h0, next(tie), 0, start)
    ]

    goal_state, goal_g = None, None

    while pq:
        tracker.update_frontier(len(pq))

        _, _, _, g, curr = heapq.heappop(pq)

        if g > best_g[curr]:
            continue

        tracker.explored += 1

        if not goals.isdisjoint(curr):
            goal_state, goal_g = curr, g
            break

        curr_lbl = state_label(curr)

        for r in rules:
            if not all(i in curr for i in r["inputs"]):
                continue

            nxt = apply_rule(curr, r)
            new_g = g + r["cost"]

            if new_g >= best_g.get(nxt, INF):
                continue

            new_h = h(nxt)

            if new_h == INF:
                continue

            best_g[nxt] = new_g
            parent[nxt] = (curr, r)

            tracker.generated += 1

            nxt_lbl = state_label(nxt)

            node_info[nxt_lbl] = {
                "state": nxt,
                "g": new_g,
                "h": new_h,
                "f": new_g + new_h
            }

            tracker.add_edge(
                curr_lbl,
                nxt_lbl,
                _edge_name(r)
            )

            heapq.heappush(
                pq,
                (new_g + new_h, new_h, next(tie), new_g, nxt)
            )

    tracker.stop()

    steps, win_edges, dish, goal_lbl = [], [], None, None

    if goal_state is not None:
        dish = min(goals & goal_state)
        goal_lbl = state_label(goal_state)
        node = goal_state

        while node in parent:
            prev, r = parent[node]

            steps.append(r["action"])

            win_edges.append(
                (state_label(prev), state_label(node), _edge_name(r))
            )

            node = prev

        steps.reverse()
        win_edges.reverse()

    chart = None

    if draw_graph:
        chart = build_search_tree(
            _graph_edges(tracker.edges, win_edges),
            [(u, v) for u, v, _ in win_edges],
            start_lbl,
            goal_lbl,
            node_info,
            algo,
        )

    return tracker.build_result(dish, steps, goal_g, chart)