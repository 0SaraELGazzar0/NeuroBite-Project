import time
import tracemalloc


class SearchTracker:
    def __init__(self, algo_name):
        self.algo = algo_name
        self._started_trace = not tracemalloc.is_tracing()
        if self._started_trace:
            tracemalloc.start()
        else:
            tracemalloc.reset_peak()

        self.t0 = time.perf_counter()
        self._elapsed = None
        self._peak_bytes = 0
        self.explored = 0
        self.generated = 1
        self.max_frontier = 1
        self.edges = []

    def update_frontier(self, size):
        if size > self.max_frontier:
            self.max_frontier = size

    def add_edge(self, parent_lbl, child_lbl, action_name):
        self.edges.append((parent_lbl, child_lbl, action_name))

    def stop(self):
        """Freeze clock and peak memory before Graphviz rendering."""
        if self._elapsed is None:
            self._elapsed = time.perf_counter() - self.t0
            _, self._peak_bytes = tracemalloc.get_traced_memory()
            if self._started_trace:
                tracemalloc.stop()

    def build_result(self, dish, steps, cost, chart):
     self.stop()

     solved = dish is not None
     return {
         "algorithm": self.algo,
         "status": "success" if solved else "failure",
         "goal_dish": dish,
         "steps": steps,
         "total_cost": cost if solved else None,
         "path_length": len(steps),
         "nodes_explored": self.explored,
         "nodes_generated": self.generated,
         "max_frontier": self.max_frontier,
         "peak_memory_kb": round(self._peak_bytes / 1024, 2),
         "time_ms": round(self._elapsed * 1000, 3),
         "tree_edges": self.edges,
         "graphviz_chart": chart,
     }


def compare_algorithms(ucs_res, astar_res):
    u_cost = ucs_res.get("total_cost")
    a_cost = astar_res.get("total_cost")

    both_solved = (
        ucs_res.get("goal_dish") is not None
        and astar_res.get("goal_dish") is not None
    )

    u_nodes = ucs_res.get("nodes_explored", 0)
    a_nodes = astar_res.get("nodes_explored", 0)

    saved = u_nodes - a_nodes

    pct = round((saved / u_nodes) * 100, 1) if u_nodes > 0 else 0.0

    return {
        "both_solved": both_solved,
        "same_cost": both_solved and (u_cost == a_cost),
        "nodes_saved": saved,
        "reduction_pct": pct,
        "ucs_generated": ucs_res.get("nodes_generated", 0),
        "astar_generated": astar_res.get("nodes_generated", 0),
        "ucs_memory_kb": ucs_res.get("peak_memory_kb", 0),
        "astar_memory_kb": astar_res.get("peak_memory_kb", 0),
        "ucs_time_ms": ucs_res.get("time_ms", 0),
        "astar_time_ms": astar_res.get("time_ms", 0),
    }


def compare_all_algorithms(results):
    """Unified comparison for BFS, DFS, DLS, UCS, and A*."""
    items = list(results.values()) if isinstance(results, dict) else list(results)
    table = []
    solved_items = []

    for r in items:
        solved = r.get("goal_dish") is not None
        if solved:
            solved_items.append(r)
        table.append({
            "algorithm": r.get("algorithm"),
            "solved": solved,
            "goal_dish": r.get("goal_dish"),
            "total_cost": r.get("total_cost"),
            "path_length": r.get("path_length", 0),
            "nodes_explored": r.get("nodes_explored", 0),
            "nodes_generated": r.get("nodes_generated", 0),
            "max_frontier": r.get("max_frontier", 0),
            "peak_memory_kb": r.get("peak_memory_kb", 0),
            "time_ms": r.get("time_ms", 0),
        })

    optimal_cost = min((r["total_cost"] for r in solved_items), default=None)
    optimal_algos = [r["algorithm"] for r in solved_items if r["total_cost"] == optimal_cost]
    least_nodes_algo = (
        min(solved_items, key=lambda r: r["nodes_explored"])["algorithm"]
        if solved_items else None
    )
    fastest_algo = (
        min(solved_items, key=lambda r: r["time_ms"])["algorithm"]
        if solved_items else None
    )

    return {
        "summary_table": table,
        "optimal_cost": optimal_cost,
        "optimal_algos": optimal_algos,
        "least_nodes_algo": least_nodes_algo,
        "fastest_algo": fastest_algo,
    }