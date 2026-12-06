from src.Data.data import GOAL_DISHES, RULES

INF = float("inf")


def _rules_in_dependency_order(prepared):
    """Order rules so that a rule comes after every rule producing its inputs.
    Returns None if the rules contain a cycle."""
    by_out = {}
    for rule in prepared:
        by_out.setdefault(rule[0], []).append(rule)

    placed, order, pending = set(), [], set(by_out)
    while pending:
        ready = [
            out for out in pending
            if all(i not in by_out or i in placed for rule in by_out[out] for i in rule[1])
        ]
        if not ready:
            return None
        for out in sorted(ready):
            order.extend(by_out[out])
            placed.add(out)
            pending.discard(out)
    return order


def make_heuristic(rules=RULES, goals=GOAL_DISHES):
    """Build h(state) once, then call it for every node (fast)."""
    goals = frozenset(goals)
    prepared = [(r["output"], frozenset(r["inputs"]), r["cost"]) for r in rules]
    order = _rules_in_dependency_order(prepared)
    acyclic = order is not None
    if not acyclic:
        order = prepared

    def h(state):
        if not goals.isdisjoint(state):
            return 0

        cost = dict.fromkeys(state, 0)          # items we already hold cost nothing
        get = cost.get
        while True:
            changed = False
            for out, inputs, c in order:
                total = c
                for item in inputs:
                    total += get(item, INF)
                if total < get(out, INF):
                    cost[out] = total
                    changed = True
            if acyclic or not changed:
                break

        return min((get(g, INF) for g in goals), default=INF)

    return h


def heuristic(state, rules=RULES, goals=GOAL_DISHES):
    """One-off call. Inside a search use make_heuristic() so the setup runs once."""
    return make_heuristic(rules, goals)(state)
