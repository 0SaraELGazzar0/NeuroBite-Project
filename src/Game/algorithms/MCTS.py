
import copy
import math
import random

from src.Game.game import make_move
from src.Data.data import (
    GAME_INGREDIENTS,
    GAME_RECIPES,
    GAME_RECIPE_SIZE,
    GAME_TABLE_SIZE,
)


# ============================================================
# 1. Hidden Recipe Management
# ============================================================

def get_possible_player_recipes(game_state):
    """
    Return all player recipes that could have been dealt initially.

    The current game generation uses combinations(GAME_RECIPES, 2):
    the first recipe belongs to the player and the second to the AI.
    """

    ai_recipe = game_state["ai_recipe"]
    ai_ingredients = set(ai_recipe["ingredients"])

    original_items = (
        set(game_state["table"])
        | set(game_state["player_items"])
        | set(game_state["ai_items"])
    )

    # The original table must contain exactly GAME_TABLE_SIZE items.
    if len(original_items) != GAME_TABLE_SIZE:
        return []

    # Find the AI recipe position in the original recipe list.
    ai_recipe_index = next(
        (
            index
            for index, recipe in enumerate(GAME_RECIPES)
            if recipe == ai_recipe
        ),
        None,
    )

    if ai_recipe_index is None:
        return []

    possible_recipes = []

    # The player recipe must precede the AI recipe
    # because the game uses combinations() in its generation.
    for recipe in GAME_RECIPES[:ai_recipe_index]:

        player_recipe = set(recipe["ingredients"])

        if len(player_recipe) != GAME_RECIPE_SIZE:
            continue

        if player_recipe == ai_ingredients:
            continue

        required_items = player_recipe | ai_ingredients

        if len(required_items) > GAME_TABLE_SIZE:
            continue

        if not required_items.issubset(original_items):
            continue

        # A complete player recipe should already end the game.
        if player_recipe.issubset(game_state["player_items"]):
            continue

        possible_recipes.append(recipe)

    return possible_recipes


def choose_hidden_recipe(game_state):
    """
    Sample a possible hidden player recipe using weighted probabilities.
    """

    possible_recipes = get_possible_player_recipes(game_state)

    if not possible_recipes:
        return None

    original_items = (
        set(game_state["table"])
        | set(game_state["player_items"])
        | set(game_state["ai_items"])
    )

    ai_ingredients = set(
        game_state["ai_recipe"]["ingredients"]
    )

    weighted_recipes = []
    weights = []

    for recipe in possible_recipes:

        required_items = (
            set(recipe["ingredients"]) | ai_ingredients
        )

        required_count = len(required_items)

        extra_pool_size = (
            len(GAME_INGREDIENTS) - required_count
        )

        extra_slots = GAME_TABLE_SIZE - required_count

        if extra_slots < 0 or extra_slots > extra_pool_size:
            continue

        if not required_items.issubset(original_items):
            continue

        number_of_possible_extra_sets = math.comb(
            extra_pool_size,
            extra_slots,
        )

        if number_of_possible_extra_sets == 0:
            continue

        # Likelihood of generating the observed table
        # given this player recipe and the known AI recipe.
        weight = 1.0 / number_of_possible_extra_sets

        weighted_recipes.append(recipe)
        weights.append(weight)

    if not weighted_recipes:
        return None

    return random.choices(
        weighted_recipes,
        weights=weights,
        k=1,
    )[0]


# ============================================================
# 2. State Management
# ============================================================

def copy_game_state(game_state):
    """Return an independent deep copy of a game state."""
    return copy.deepcopy(game_state)


def get_ai_information(game_state):
    """
    Return only information observable to the AI.
    The player's recipe is never included.
    """

    return {
        "ai_recipe": copy.deepcopy(game_state["ai_recipe"]),
        "table": game_state["table"].copy(),
        "ai_items": game_state["ai_items"].copy(),
        "player_items": game_state["player_items"].copy(),
        "current_turn": game_state["current_turn"],
        "ai_moves": game_state["ai_moves"],
        "player_moves": game_state["player_moves"],
        "game_over": game_state["game_over"],
        "winner": game_state["winner"],
    }


def create_simulation_state(ai_info):
    """
    Create a complete simulation state using a sampled hidden recipe.
    """

    hidden_recipe = choose_hidden_recipe(ai_info)

    if hidden_recipe is None:
        return None

    simulation_state = copy_game_state(ai_info)

    simulation_state["player_recipe"] = copy.deepcopy(
        hidden_recipe
    )

    simulation_state["game_over"] = False
    simulation_state["winner"] = None

    return simulation_state


def get_observation_key(game_state):
    """
    Build a key from the AI-visible state.
    The hidden player recipe is deliberately excluded.
    """

    return (
        tuple(sorted(game_state["table"])),
        tuple(sorted(game_state["ai_items"])),
        tuple(sorted(game_state["player_items"])),
        game_state["current_turn"],
        game_state["ai_moves"],
        game_state["player_moves"],
        game_state["game_over"],
        game_state["winner"],
    )


# ============================================================
# 3. MCTS Node
# ============================================================

class MCTSNode:
    """
    A node represents one AI-observable information state.

    action_stats aggregates statistics for an action.
    outcomes stores separate children for different observable outcomes.
    """

    def __init__(self, state, parent=None, action=None):

        self.state = get_ai_information(state)

        self.parent = parent
        self.action = action

        self.children = []
        self.outcomes = {}

        self.visits = 0
        self.total_reward = 0.0

        self.action_stats = {}

        self.untried_actions = (
            []
            if self.state["game_over"]
            else self.state["table"].copy()
        )


# ============================================================
# 4. Selection - UCT
# ============================================================

def calculate_uct(
    node,
    player="ai",
    exploration_constant=1.414,
):
    """
    Calculate the traditional UCT score for a child node.

    1 = AI win
    0 = Player win
    0.5 = Draw
    """

    if node.visits == 0:
        return float("inf")

    if node.parent is None:
        return 0.0

    average_reward = node.total_reward / node.visits

    if player == "player":
        average_reward = 1.0 - average_reward

    exploration = exploration_constant * math.sqrt(
        math.log(max(1, node.parent.visits)) / node.visits
    )

    return average_reward + exploration


def _calculate_action_uct(
    node,
    action,
    player,
    exploration_constant=1.414,
):
    """Calculate UCT using statistics aggregated for one action."""

    visits, total_reward = node.action_stats[action]

    if visits == 0:
        return float("inf")

    average_reward = total_reward / visits

    if player == "player":
        average_reward = 1.0 - average_reward

    exploration = exploration_constant * math.sqrt(
        math.log(max(1, node.visits)) / visits
    )

    return average_reward + exploration


def select_best_action(node, player=None):
    """Select the best explored action using UCT."""

    if not node.action_stats:
        return None

    if player is None:
        player = node.state["current_turn"]

    return max(
        node.action_stats,
        key=lambda action: _calculate_action_uct(
            node,
            action,
            player,
        ),
    )


def select_best_child(node, player=None):
    """Return a child belonging to the best UCT action."""

    if player is None:
        player = node.state["current_turn"]

    best_action = select_best_action(node, player)

    if best_action is None:
        return None

    action_outcomes = node.outcomes.get(
        best_action,
        {},
    )

    if not action_outcomes:
        return None

    return max(
        action_outcomes.values(),
        key=lambda child: child.visits,
    )


# ============================================================
# 5. Expansion
# ============================================================

def _take_action(node, simulation_state, selected_action):
    """
    Apply an action and retrieve/create the child matching
    the resulting observable state.
    """

    if selected_action not in simulation_state["table"]:
        raise RuntimeError(
            "Selected action is not available in simulation state!"
        )

    current_player = simulation_state["current_turn"]

    make_move(
        simulation_state,
        current_player,
        selected_action,
    )

    observation_key = get_observation_key(
        simulation_state
    )

    node.action_stats.setdefault(
        selected_action,
        [0, 0.0],
    )

    node.outcomes.setdefault(
        selected_action,
        {},
    )

    action_outcomes = node.outcomes[selected_action]

    child = action_outcomes.get(observation_key)

    is_new_child = child is None

    if is_new_child:

        child = MCTSNode(
            simulation_state,
            parent=node,
            action=selected_action,
        )

        action_outcomes[observation_key] = child
        node.children.append(child)

    return child, simulation_state, is_new_child


def expand_node(node, simulation_state):
    """Expand one untried action and return its child and new state."""

    if not node.untried_actions:
        return None, simulation_state

    selected_action = random.choice(
        node.untried_actions
    )

    node.untried_actions.remove(selected_action)

    child, new_state, _ = _take_action(
        node,
        copy_game_state(simulation_state),
        selected_action,
    )

    return child, new_state


# ============================================================
# 6. Rollout Policy
# ============================================================

def select_rollout_move(simulation_state, player):
    """
    Choose a rollout move using only the current player's own recipe.
    """

    available_items = simulation_state["table"]

    if not available_items:
        return None

    recipe_key = f"{player}_recipe"
    collected_key = f"{player}_items"

    own_recipe = set(
        simulation_state[recipe_key]["ingredients"]
    )

    own_items = set(
        simulation_state[collected_key]
    )

    needed_items = own_recipe - own_items

    useful_items = [
        item
        for item in available_items
        if item in needed_items
    ]

    if useful_items:
        return random.choice(useful_items)

    return random.choice(available_items)


# ============================================================
# 7. Rollout
# ============================================================

def run_rollout(simulation_state):
    """Simulate moves until the game reaches a terminal state."""

    rollout_state = copy_game_state(simulation_state)

    while not rollout_state["game_over"]:

        current_player = rollout_state["current_turn"]

        selected_item = select_rollout_move(
            rollout_state,
            current_player,
        )

        if selected_item is None:
            raise RuntimeError(
                "Rollout stopped before reaching a terminal state!"
            )

        make_move(
            rollout_state,
            current_player,
            selected_item,
        )

    return rollout_state


# ============================================================
# 8. Rollout Result
# ============================================================

def get_rollout_result(simulation_state):
    """
    Convert a terminal game result into a numerical reward.

    1.0 = AI wins
    0.0 = Player wins
    0.5 = Draw
    """

    if not simulation_state["game_over"]:
        raise ValueError(
            "Cannot calculate reward for a non-terminal state!"
        )

    if simulation_state["winner"] == "ai":
        return 1.0

    if simulation_state["winner"] == "player":
        return 0.0

    if simulation_state["winner"] == "draw":
        return 0.5

    raise ValueError("Invalid game winner!")


# ============================================================
# 9. Simulation
# ============================================================

def run_simulation(simulation_state):
    """Run one rollout and return its final reward."""

    final_state = run_rollout(simulation_state)

    return get_rollout_result(final_state)


# ============================================================
# 10. Backpropagation
# ============================================================

def backpropagate(node, reward):
    """
    Update node statistics and parent action statistics
    from the reached node back to the root.
    """

    current_node = node

    while current_node is not None:

        current_node.visits += 1
        current_node.total_reward += reward

        parent = current_node.parent

        if parent is not None:

            action = current_node.action

            parent.action_stats.setdefault(
                action,
                [0, 0.0],
            )

            parent.action_stats[action][0] += 1
            parent.action_stats[action][1] += reward

        current_node = parent


# ============================================================
# 11. MCTS Iteration
# ============================================================

def run_mcts_iteration(root):
    """Perform one Information Set MCTS iteration."""

    simulation_state = create_simulation_state(
        root.state
    )

    if simulation_state is None:
        raise ValueError(
            "No possible hidden recipe found!"
        )

    node = root

    while not simulation_state["game_over"]:

        # Expand an action that has not been explored.
        if node.untried_actions:

            child, simulation_state = expand_node(
                node,
                simulation_state,
            )

            if child is None:
                break

            node = child
            break

        # All actions have been expanded: select using UCT.
        current_player = simulation_state["current_turn"]

        selected_action = select_best_action(
            node,
            current_player,
        )

        if selected_action is None:
            break

        child, simulation_state, is_new_child = _take_action(
            node,
            simulation_state,
            selected_action,
        )

        node = child

        # A new observable outcome has been discovered.
        if is_new_child:
            break

    if simulation_state["game_over"]:

        reward = get_rollout_result(
            simulation_state
        )

    else:

        reward = run_simulation(
            simulation_state
        )

    backpropagate(
        node,
        reward,
    )


# ============================================================
# 12. Main MCTS Search
# ============================================================

def run_mcts(game_state, iterations=100):
    """Run MCTS and return the best action for the AI."""

    if (
        isinstance(iterations, bool)
        or not isinstance(iterations, int)
        or iterations <= 0
    ):
        raise ValueError(
            "Iterations must be a positive integer!"
        )

    if game_state["game_over"]:
        raise ValueError(
            "Cannot run MCTS on a finished game!"
        )

    ai_info = get_ai_information(game_state)

    if ai_info["current_turn"] != "ai":
        raise ValueError(
            "It is not the AI's turn!"
        )

    if not ai_info["table"]:
        return None

    # --------------------------------------------------------
    # Check for an immediate AI win before running MCTS.
    # This does not require knowing the player's hidden recipe.
    # --------------------------------------------------------

    for action in ai_info["table"]:

        test_state = copy_game_state(game_state)

        make_move(
            test_state,
            "ai",
            action,
        )

        if (
            test_state["game_over"]
            and test_state["winner"] == "ai"
        ):
            return action

    # --------------------------------------------------------
    # Check whether at least one hidden recipe is possible.
    # --------------------------------------------------------

    if not get_possible_player_recipes(ai_info):
        raise ValueError(
            "No possible hidden player recipe found!"
        )

    # --------------------------------------------------------
    # Run MCTS.
    # --------------------------------------------------------

    root = MCTSNode(ai_info)

    for _ in range(iterations):
        run_mcts_iteration(root)

    if not root.action_stats:
        return None

    # Prefer the most visited action.
    # Use average AI reward as a tie-breaker.
    best_action = max(
        root.action_stats,
        key=lambda action: (
            root.action_stats[action][0],
            (
                root.action_stats[action][1]
                / root.action_stats[action][0]
                if root.action_stats[action][0] > 0
                else 0.0
            ),
        ),
    )

    return best_action
