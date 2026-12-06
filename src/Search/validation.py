from src.Data.data import INGREDIENTS, INTERMEDIATE_ITEMS, GOAL_DISHES


def validate_search_state(items, *, rules=None, goals=None):
    """Validate search input and return an immutable state."""

    if items is None or isinstance(items, (str, bytes)):
        raise ValueError("Ingredients must be an iterable of item names")

    try:
        items = list(items)
    except TypeError as exc:
        raise ValueError("Ingredients must be iterable") from exc

    if any(not isinstance(item, str) for item in items):
        raise ValueError("All ingredients must be strings")

    if rules is None:
        known_items = (
            set(INGREDIENTS)
            | set(INTERMEDIATE_ITEMS)
            | set(GOAL_DISHES)
        )
    else:
        known_items = set(goals or ())

        for rule in rules:
            known_items.update(rule["inputs"])
            known_items.add(rule["output"])

    unknown_items = set(items) - known_items

    if unknown_items:
        raise ValueError(
            f"Unknown ingredients: {', '.join(sorted(unknown_items))}"
        )

    return frozenset(items)