import pytest

from src.Search.uninformed.uninformed import run_search


@pytest.mark.parametrize("depth", [-1, 0, 2.5, True, False, "3", None])
def test_invalid_depth(depth):
    with pytest.raises(ValueError):
        run_search(["eggs", "oil", "cheese"], "DLS", depth_limit=depth)


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS"])
def test_omelette_solution(algorithm):
    result = run_search(
        ["eggs", "oil", "cheese"],
        algorithm,
        depth_limit=3
    )

    assert result["goal_dish"] == "Omelette"
    assert result["total_cost"] == 9
    assert result["path_length"] == 2


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS"])
def test_no_solution(algorithm):
    result = run_search(["water", "oil"], algorithm)

    assert result["goal_dish"] is None
    assert result["steps"] == []
    assert result["path_length"] == 0


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS"])
def test_empty_ingredients(algorithm):
    result = run_search([], algorithm)

    assert result["goal_dish"] is None
    assert result["steps"] == []


def test_dls_insufficient_depth():
    result = run_search(
        ["eggs", "oil", "cheese"],
        "DLS",
        depth_limit=1
    )

    assert result["goal_dish"] is None


def test_dls_sufficient_depth():
    result = run_search(
        ["eggs", "oil", "cheese"],
        "DLS",
        depth_limit=2
    )

    assert result["goal_dish"] == "Omelette"


def test_invalid_algorithm():
    with pytest.raises(ValueError):
        run_search(["eggs", "oil"], "INVALID")


@pytest.mark.parametrize("algorithm, function_name", [
    ("DFS", "_dfs"),
    ("BFS", "_bfs"),
    ("DLS", "_dls"),
])
def test_algorithm_dispatch(monkeypatch, algorithm, function_name):
    from src.Search.uninformed import uninformed

    expected = {"algorithm": algorithm}

    def fake_search(*args, **kwargs):
        return expected

    monkeypatch.setattr(uninformed, function_name, fake_search)

    result = uninformed.run_search(
        ["eggs", "oil", "cheese"],
        algorithm
    )

    assert result is expected


@pytest.mark.parametrize("algorithm", ["DFS", "BFS", "DLS"])
def test_algorithm_name(algorithm):
    result = run_search(["eggs", "oil", "cheese"], algorithm)

    assert result["algorithm"] == algorithm