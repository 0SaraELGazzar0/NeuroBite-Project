import pytest

from src.Search.uninformed.uninformed import run_search


@pytest.mark.parametrize("depth", [2, 3, 4])
def test_dls_success(depth):
    result = run_search(
        ["eggs", "oil", "cheese"],
        "DLS",
        depth_limit=depth
    )

    assert result["status"] == "success"
    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 9
    assert result["path_length"] == 2


def test_dls_cutoff():
    result = run_search(
        ["eggs", "oil", "cheese"],
        "DLS",
        depth_limit=1
    )

    assert result["status"] == "cutoff"
    assert result["goal_dish"] is None
    assert result["steps"] == []


@pytest.mark.parametrize("depth", [1, 2, 3])
def test_dls_failure(depth):
    result = run_search(
        ["water", "oil"],
        "DLS",
        depth_limit=depth
    )

    assert result["status"] == "failure"
    assert result["goal_dish"] is None
    assert result["steps"] == []


def test_dls_empty_input():
    result = run_search([], "DLS", depth_limit=3)

    assert result["status"] == "failure"
    assert result["goal_dish"] is None
    assert result["steps"] == []
    assert result["path_length"] == 0


def test_dls_initial_goal():
    result = run_search(
        ["Omelette"],
        "DLS",
        depth_limit=1
    )

    assert result["status"] == "success"
    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 0
    assert result["steps"] == []
    assert result["path_length"] == 0

def test_dls_multiple_paths(monkeypatch):
    from src.Search.uninformed import uninformed

    transitions = {
        "S": ["B", "A"],
        "A": ["C"],
        "C": ["D"],
        "B": ["D"],
        "D": [],
    }

    def fake_rules(state):
        current = next(iter(state))

        return [
            {
                "inputs": [current],
                "output": child,
                "action": f"{current} -> {child}",
                "cost": 1
            }
            for child in transitions[current]
        ]

    monkeypatch.setattr(
        uninformed,
        "get_applicable_rules",
        fake_rules
    )

    monkeypatch.setattr(
        uninformed,
        "is_goal",
        lambda state: False
    )

    result = uninformed._dls(
        frozenset({"S"}),
        depth_limit=2
    )

    assert result["status"] == "failure"
    assert result["goal_dish"] is None
    assert result["nodes_explored"] == 5