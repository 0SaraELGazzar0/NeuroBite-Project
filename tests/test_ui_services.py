"""Tests for the UI helper layer (no Streamlit needed)."""
from src.Data.data import INGREDIENTS
from src.UI.services import (
    ALGO_ORDER,
    benchmark_rows,
    dish_feasibility,
    run_algorithm,
    run_all_algorithms,
    surprise_fridge,
)
from src.UI.graph_widget import build_graph_html
from src.UI.charts import build_chart_html

FRIDGE = ["eggs", "oil", "cheese"]


def test_every_algorithm_returns_a_dish_for_a_simple_fridge():
    for algo in ALGO_ORDER:
        res = run_algorithm(algo, FRIDGE, depth_limit=3)
        assert res["goal_dish"] == "Omelette"
        assert res["total_cost"] == 9


def test_unreachable_fridge_gives_no_dish():
    for algo in ALGO_ORDER:
        assert run_algorithm(algo, ["water", "oil"])["goal_dish"] is None


def test_benchmark_marks_exactly_one_winner():
    summary = benchmark_rows(run_all_algorithms(FRIDGE))
    assert summary["winner"] in ALGO_ORDER
    assert sum(r["is_winner"] for r in summary["rows"]) == 1


def test_feasibility_and_surprise():
    assert dish_feasibility(FRIDGE)[0]["name"] == "Omelette"
    assert dish_feasibility(FRIDGE)[0]["ready"]
    fridge = surprise_fridge()
    assert set(fridge) <= set(INGREDIENTS)
    assert dish_feasibility(fridge)[0]["ready"]


def test_widgets_build_html():
    res = run_algorithm("A*", FRIDGE)
    html = build_graph_html(res["graphviz_chart"], "A*", "LR")
    assert "<svg" in html or "viz" in html.lower()
    assert "CFG" in build_chart_html([1, 2], [{"name": "x", "values": [0.1, 0.2], "color": "#000"}])
