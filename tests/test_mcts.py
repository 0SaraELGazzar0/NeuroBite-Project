import copy
import math
import random
import unittest
from unittest.mock import patch

from src.Data.data import (
    GAME_INGREDIENTS,
    GAME_RECIPES,
    GAME_RECIPE_SIZE,
    GAME_TABLE_SIZE,
)

from src.Game.game import create_game_state, make_move

from src.Game.algorithms.MCTS import (
    get_possible_player_recipes,
    choose_hidden_recipe,
    copy_game_state,
    get_ai_information,
    create_simulation_state,
    get_observation_key,
    MCTSNode,
    calculate_uct,
    _calculate_action_uct,
    select_best_action,
    select_best_child,
    _take_action,
    expand_node,
    select_rollout_move,
    run_rollout,
    get_rollout_result,
    run_simulation,
    backpropagate,
    run_mcts_iteration,
    run_mcts,
)


# ============================================================
# 1. Helper Functions
# ============================================================

def create_ai_turn_state():
    """
    Create a valid game state where it is AI's turn.
    """

    for _ in range(200):

        state = create_game_state()

        while not state["game_over"]:

            if state["current_turn"] == "ai":
                return state

            action = random.choice(state["table"])

            make_move(
                state,
                state["current_turn"],
                action,
            )

    raise RuntimeError(
        "Could not create a valid AI-turn state."
    )


def create_immediate_win_state():
    """
    Find a naturally generated game state where AI
    has one missing recipe ingredient available.
    """

    for _ in range(2000):

        state = create_game_state()

        while not state["game_over"]:

            if state["current_turn"] == "ai":

                ai_recipe = set(
                    state["ai_recipe"]["ingredients"]
                )

                ai_items = set(
                    state["ai_items"]
                )

                missing = ai_recipe - ai_items

                if (
                    len(missing) == 1
                    and next(iter(missing)) in state["table"]
                ):
                    return state, next(iter(missing))

            action = random.choice(state["table"])

            make_move(
                state,
                state["current_turn"],
                action,
            )

    return None, None


# ============================================================
# 2. Hidden Recipe Tests
# ============================================================

class TestHiddenRecipes(unittest.TestCase):

    def setUp(self):
        random.seed(100)
        self.state = create_ai_turn_state()

    def test_returns_list(self):

        result = get_possible_player_recipes(
            get_ai_information(self.state)
        )

        self.assertIsInstance(result, list)

    def test_actual_recipe_is_possible(self):

        possible = get_possible_player_recipes(
            get_ai_information(self.state)
        )

        self.assertIn(
            self.state["player_recipe"],
            possible,
        )

    def test_all_candidates_have_correct_size(self):

        possible = get_possible_player_recipes(
            get_ai_information(self.state)
        )

        for recipe in possible:

            self.assertEqual(
                len(set(recipe["ingredients"])),
                GAME_RECIPE_SIZE,
            )

    def test_all_candidates_exist_in_game_data(self):

        possible = get_possible_player_recipes(
            get_ai_information(self.state)
        )

        for recipe in possible:
            self.assertIn(recipe, GAME_RECIPES)

    def test_candidates_do_not_equal_ai_recipe(self):

        possible = get_possible_player_recipes(
            get_ai_information(self.state)
        )

        ai_recipe = set(
            self.state["ai_recipe"]["ingredients"]
        )

        for recipe in possible:

            self.assertNotEqual(
                set(recipe["ingredients"]),
                ai_recipe,
            )

    def test_candidate_ingredients_exist_in_original_items(self):

        ai_info = get_ai_information(self.state)

        original_items = (
            set(ai_info["table"])
            | set(ai_info["player_items"])
            | set(ai_info["ai_items"])
        )

        possible = get_possible_player_recipes(ai_info)

        for recipe in possible:

            required = (
                set(recipe["ingredients"])
                | set(ai_info["ai_recipe"]["ingredients"])
            )

            self.assertTrue(
                required.issubset(original_items)
            )

    def test_complete_player_recipe_is_not_candidate(self):

        state = copy.deepcopy(self.state)

        state["player_items"] = list(
            state["player_recipe"]["ingredients"]
        )

        result = get_possible_player_recipes(
            get_ai_information(state)
        )

        self.assertNotIn(
            state["player_recipe"],
            result,
        )

    def test_invalid_ai_recipe_returns_empty_list(self):

        ai_info = get_ai_information(self.state)

        ai_info["ai_recipe"] = {
            "name": "Invalid Recipe",
            "ingredients": ["invalid_item"],
        }

        result = get_possible_player_recipes(ai_info)

        self.assertEqual(result, [])

    def test_wrong_original_table_size_returns_empty_list(self):

        ai_info = get_ai_information(self.state)

        ai_info["table"].pop()

        result = get_possible_player_recipes(ai_info)

        self.assertEqual(result, [])


# ============================================================
# 3. Hidden Recipe Sampling Tests
# ============================================================

class TestRecipeSampling(unittest.TestCase):

    def setUp(self):
        random.seed(200)
        self.state = create_ai_turn_state()
        self.ai_info = get_ai_information(self.state)

    def test_sampled_recipe_is_not_none(self):

        result = choose_hidden_recipe(self.ai_info)

        self.assertIsNotNone(result)

    def test_sampled_recipe_is_possible(self):

        possible = get_possible_player_recipes(
            self.ai_info
        )

        sampled = choose_hidden_recipe(
            self.ai_info
        )

        self.assertIn(sampled, possible)

    def test_sampling_does_not_modify_state(self):

        original = copy.deepcopy(self.ai_info)

        choose_hidden_recipe(self.ai_info)

        self.assertEqual(self.ai_info, original)

    def test_sampling_returns_none_without_candidates(self):

        with patch(
            "src.Game.algorithms.MCTS.get_possible_player_recipes",
            return_value=[],
        ):

            result = choose_hidden_recipe(self.ai_info)

        self.assertIsNone(result)

    def test_sampling_uses_weighted_choices(self):

        with patch(
            "src.Game.algorithms.MCTS.random.choices",
            wraps=random.choices,
        ) as mocked_choices:

            choose_hidden_recipe(self.ai_info)

            mocked_choices.assert_called_once()

            args, kwargs = mocked_choices.call_args

            population = (
                args[0]
                if args
                else kwargs["population"]
            )

            weights = (
                kwargs["weights"]
                if "weights" in kwargs
                else args[1]
            )

            self.assertEqual(
                kwargs["k"],
                1,
            )

            self.assertEqual(
                len(population),
                len(weights),
            )

            self.assertTrue(
                all(weight > 0 for weight in weights)
            )


# ============================================================
# 4. State Management Tests
# ============================================================

class TestStateManagement(unittest.TestCase):

    def setUp(self):
        self.state = create_ai_turn_state()

    def test_copy_is_independent(self):

        copied = copy_game_state(self.state)

        copied["table"].clear()

        self.assertNotEqual(
            copied["table"],
            self.state["table"],
        )

    def test_copy_preserves_original_values(self):

        original = copy.deepcopy(self.state)

        copy_game_state(self.state)

        self.assertEqual(self.state, original)

    def test_ai_information_excludes_player_recipe(self):

        ai_info = get_ai_information(self.state)

        self.assertNotIn(
            "player_recipe",
            ai_info,
        )

    def test_ai_information_contains_required_fields(self):

        ai_info = get_ai_information(self.state)

        required = {
            "ai_recipe",
            "table",
            "ai_items",
            "player_items",
            "current_turn",
            "ai_moves",
            "player_moves",
            "game_over",
            "winner",
        }

        self.assertEqual(
            set(ai_info.keys()),
            required,
        )

    def test_ai_information_is_independent(self):

        ai_info = get_ai_information(self.state)

        ai_info["table"].clear()

        self.assertNotEqual(
            ai_info["table"],
            self.state["table"],
        )

    def test_ai_information_does_not_expose_original_recipe_object(self):

        ai_info = get_ai_information(self.state)

        self.assertIsNot(
            ai_info["ai_recipe"],
            self.state["ai_recipe"],
        )


# ============================================================
# 5. Simulation State Tests
# ============================================================

class TestSimulationState(unittest.TestCase):

    def setUp(self):

        self.state = create_ai_turn_state()

        self.ai_info = get_ai_information(
            self.state
        )

    def test_simulation_is_created(self):

        result = create_simulation_state(
            self.ai_info
        )

        self.assertIsNotNone(result)

    def test_simulation_contains_player_recipe(self):

        result = create_simulation_state(
            self.ai_info
        )

        self.assertIn(
            "player_recipe",
            result,
        )

    def test_simulation_preserves_visible_information(self):

        result = create_simulation_state(
            self.ai_info
        )

        for key in self.ai_info:

            self.assertEqual(
                result[key],
                self.ai_info[key],
            )

    def test_simulation_recipe_is_possible(self):

        result = create_simulation_state(
            self.ai_info
        )

        possible = get_possible_player_recipes(
            self.ai_info
        )

        self.assertIn(
            result["player_recipe"],
            possible,
        )

    def test_simulation_does_not_modify_ai_information(self):

        original = copy.deepcopy(self.ai_info)

        create_simulation_state(self.ai_info)

        self.assertEqual(
            self.ai_info,
            original,
        )

    def test_simulation_returns_none_without_recipe(self):

        with patch(
            "src.Game.algorithms.MCTS.choose_hidden_recipe",
            return_value=None,
        ):

            result = create_simulation_state(
                self.ai_info
            )

        self.assertIsNone(result)


# ============================================================
# 6. Observation Key Tests
# ============================================================

class TestObservationKey(unittest.TestCase):

    def setUp(self):
        self.state = create_ai_turn_state()

    def test_same_visible_state_has_same_key(self):

        first = get_observation_key(self.state)

        second = get_observation_key(
            copy.deepcopy(self.state)
        )

        self.assertEqual(first, second)

    def test_hidden_recipe_does_not_change_key(self):

        first = copy.deepcopy(self.state)
        second = copy.deepcopy(self.state)

        second["player_recipe"] = {
            "name": "Different Recipe",
            "ingredients": ["A", "B", "C"],
        }

        self.assertEqual(
            get_observation_key(first),
            get_observation_key(second),
        )

    def test_table_change_changes_key(self):

        first = get_observation_key(self.state)

        changed = copy.deepcopy(self.state)
        changed["table"].pop()

        second = get_observation_key(changed)

        self.assertNotEqual(first, second)

    def test_turn_change_changes_key(self):

        first = get_observation_key(self.state)

        changed = copy.deepcopy(self.state)
        changed["current_turn"] = "player"

        second = get_observation_key(changed)

        self.assertNotEqual(first, second)


# ============================================================
# 7. MCTS Node Tests
# ============================================================

class TestMCTSNode(unittest.TestCase):

    def setUp(self):
        self.state = create_ai_turn_state()

    def test_node_stores_visible_state(self):

        node = MCTSNode(self.state)

        self.assertNotIn(
            "player_recipe",
            node.state,
        )

    def test_node_starts_with_zero_visits(self):

        node = MCTSNode(self.state)

        self.assertEqual(node.visits, 0)

    def test_node_starts_with_zero_reward(self):

        node = MCTSNode(self.state)

        self.assertEqual(node.total_reward, 0.0)

    def test_node_initializes_untried_actions(self):

        node = MCTSNode(self.state)

        self.assertEqual(
            set(node.untried_actions),
            set(self.state["table"]),
        )

    def test_node_has_no_untried_actions_when_terminal(self):

        state = copy.deepcopy(self.state)
        state["game_over"] = True

        node = MCTSNode(state)

        self.assertEqual(
            node.untried_actions,
            [],
        )


# ============================================================
# 8. UCT Tests
# ============================================================

class TestUCT(unittest.TestCase):

    def setUp(self):

        self.state = create_ai_turn_state()
        self.root = MCTSNode(self.state)

    def test_unvisited_child_has_infinite_uct(self):

        child = MCTSNode(
            self.state,
            parent=self.root,
        )

        self.assertEqual(
            calculate_uct(child),
            float("inf"),
        )

    def test_unvisited_root_has_infinite_uct(self):

        self.assertEqual(
            calculate_uct(self.root),
            float("inf"),
        )

    def test_ai_uct_calculation(self):

        self.root.visits = 10

        child = MCTSNode(
            self.state,
            parent=self.root,
        )

        child.visits = 5
        child.total_reward = 4.0

        expected = (
            0.8
            + 1.414 * math.sqrt(
                math.log(10) / 5
            )
        )

        result = calculate_uct(child, "ai")

        self.assertAlmostEqual(
            result,
            expected,
        )

    def test_player_uct_uses_opposite_reward(self):

        self.root.visits = 10

        child = MCTSNode(
            self.state,
            parent=self.root,
        )

        child.visits = 5
        child.total_reward = 4.0

        result = calculate_uct(child, "player")

        expected = (
            0.2
            + 1.414 * math.sqrt(
                math.log(10) / 5
            )
        )

        self.assertAlmostEqual(
            result,
            expected,
        )

    def test_action_uct_calculation(self):

        action = self.state["table"][0]

        self.root.visits = 10

        self.root.action_stats[action] = [
            5,
            4.0,
        ]

        expected = (
            0.8
            + 1.414 * math.sqrt(
                math.log(10) / 5
            )
        )

        result = _calculate_action_uct(
            self.root,
            action,
            "ai",
        )

        self.assertAlmostEqual(
            result,
            expected,
        )

    def test_player_action_uct(self):

        action = self.state["table"][0]

        self.root.visits = 10

        self.root.action_stats[action] = [
            5,
            4.0,
        ]

        result = _calculate_action_uct(
            self.root,
            action,
            "player",
        )

        expected = (
            0.2
            + 1.414 * math.sqrt(
                math.log(10) / 5
            )
        )

        self.assertAlmostEqual(
            result,
            expected,
        )


# ============================================================
# 9. Selection Tests
# ============================================================

class TestSelection(unittest.TestCase):

    def setUp(self):

        self.state = create_ai_turn_state()
        self.root = MCTSNode(self.state)

    def test_empty_stats_returns_none(self):

        self.assertIsNone(
            select_best_action(self.root)
        )

    def test_best_action_is_valid(self):

        for action in self.state["table"]:

            self.root.action_stats[action] = [
                5,
                3.0,
            ]

        result = select_best_action(self.root)

        self.assertIn(
            result,
            self.state["table"],
        )

    def test_best_action_uses_uct(self):

        actions = self.state["table"]

        self.root.visits = 100

        self.root.action_stats[actions[0]] = [
            50,
            50.0,
        ]

        self.root.action_stats[actions[1]] = [
            50,
            0.0,
        ]

        result = select_best_action(
            self.root,
            "ai",
        )

        self.assertEqual(
            result,
            actions[0],
        )

    def test_select_best_child_without_outcomes(self):

        action = self.state["table"][0]

        self.root.action_stats[action] = [
            5,
            3.0,
        ]

        self.assertIsNone(
            select_best_child(self.root)
        )

    def test_select_best_child_returns_most_visited_outcome(self):

        action = self.state["table"][0]

        self.root.action_stats[action] = [
            10,
            5.0,
        ]

        child1 = MCTSNode(
            self.state,
            parent=self.root,
            action=action,
        )

        child2 = MCTSNode(
            self.state,
            parent=self.root,
            action=action,
        )

        child1.visits = 3
        child2.visits = 7

        self.root.outcomes[action] = {
            ("outcome1",): child1,
            ("outcome2",): child2,
        }

        result = select_best_child(self.root)

        self.assertIs(result, child2)


# ============================================================
# 10. Expansion Tests
# ============================================================

class TestExpansion(unittest.TestCase):

    def setUp(self):

        self.state = create_ai_turn_state()

        self.simulation = create_simulation_state(
            get_ai_information(self.state)
        )

        self.root = MCTSNode(self.simulation)

    def test_expand_node_returns_child(self):

        child, new_state = expand_node(
            self.root,
            self.simulation,
        )

        self.assertIsNotNone(child)
        self.assertIsNotNone(new_state)

    def test_expansion_removes_one_untried_action(self):

        initial_count = len(
            self.root.untried_actions
        )

        expand_node(
            self.root,
            self.simulation,
        )

        self.assertEqual(
            len(self.root.untried_actions),
            initial_count - 1,
        )

    def test_expansion_does_not_modify_original_state(self):

        original = copy.deepcopy(self.simulation)

        expand_node(
            self.root,
            self.simulation,
        )

        self.assertEqual(
            self.simulation,
            original,
        )

    def test_expand_node_with_no_actions(self):

        self.root.untried_actions = []

        child, state = expand_node(
            self.root,
            self.simulation,
        )

        self.assertIsNone(child)
        self.assertIs(state, self.simulation)

    def test_take_action_creates_child(self):

        action = self.simulation["table"][0]

        child, new_state, is_new = _take_action(
            self.root,
            copy.deepcopy(self.simulation),
            action,
        )

        self.assertIsNotNone(child)
        self.assertTrue(is_new)

        self.assertNotIn(
            action,
            new_state["table"],
        )

    def test_take_action_rejects_invalid_action(self):

        with self.assertRaises(RuntimeError):

            _take_action(
                self.root,
                copy.deepcopy(self.simulation),
                "invalid_item",
            )

    def test_same_action_and_observation_reuse_child(self):

        action = self.simulation["table"][0]

        first_child, _, first_new = _take_action(
            self.root,
            copy.deepcopy(self.simulation),
            action,
        )

        second_child, _, second_new = _take_action(
            self.root,
            copy.deepcopy(self.simulation),
            action,
        )

        self.assertTrue(first_new)
        self.assertFalse(second_new)

        self.assertIs(
            first_child,
            second_child,
        )


# ============================================================
# 11. Rollout Policy Tests
# ============================================================

class TestRolloutPolicy(unittest.TestCase):

    def setUp(self):

        state = create_ai_turn_state()

        self.simulation = create_simulation_state(
            get_ai_information(state)
        )

    def test_rollout_move_is_available(self):

        player = self.simulation["current_turn"]

        action = select_rollout_move(
            self.simulation,
            player,
        )

        self.assertIn(
            action,
            self.simulation["table"],
        )

    def test_rollout_prefers_own_recipe_ingredient(self):

        player = self.simulation["current_turn"]

        recipe_key = f"{player}_recipe"
        items_key = f"{player}_items"

        needed = (
            set(self.simulation[recipe_key]["ingredients"])
            - set(self.simulation[items_key])
        )

        useful = (
            needed
            & set(self.simulation["table"])
        )

        if useful:

            action = select_rollout_move(
                self.simulation,
                player,
            )

            self.assertIn(action, useful)

    def test_empty_table_returns_none(self):

        state = copy.deepcopy(self.simulation)
        state["table"] = []

        result = select_rollout_move(
            state,
            state["current_turn"],
        )

        self.assertIsNone(result)

    def test_rollout_does_not_use_opponent_recipe_for_selection(self):

        player = self.simulation["current_turn"]

        own_recipe_key = f"{player}_recipe"
        own_items_key = f"{player}_items"

        needed = (
            set(self.simulation[own_recipe_key]["ingredients"])
            - set(self.simulation[own_items_key])
        )

        useful = needed & set(self.simulation["table"])

        if useful:

            for _ in range(20):

                action = select_rollout_move(
                    self.simulation,
                    player,
                )

                self.assertIn(action, useful)


# ============================================================
# 12. Rollout Tests
# ============================================================

class TestRollout(unittest.TestCase):

    def setUp(self):

        state = create_ai_turn_state()

        self.simulation = create_simulation_state(
            get_ai_information(state)
        )

    def test_rollout_reaches_terminal_state(self):

        result = run_rollout(self.simulation)

        self.assertTrue(result["game_over"])

    def test_rollout_returns_valid_winner(self):

        result = run_rollout(self.simulation)

        self.assertIn(
            result["winner"],
            ["ai", "player", "draw"],
        )

    def test_rollout_does_not_modify_original_state(self):

        original = copy.deepcopy(self.simulation)

        run_rollout(self.simulation)

        self.assertEqual(
            self.simulation,
            original,
        )

    def test_rollout_preserves_recipe_information(self):

        result = run_rollout(self.simulation)

        self.assertEqual(
            result["ai_recipe"],
            self.simulation["ai_recipe"],
        )

        self.assertEqual(
            result["player_recipe"],
            self.simulation["player_recipe"],
        )


# ============================================================
# 13. Rollout Result Tests
# ============================================================

class TestRolloutResult(unittest.TestCase):

    def test_ai_win(self):

        state = {
            "game_over": True,
            "winner": "ai",
        }

        self.assertEqual(
            get_rollout_result(state),
            1.0,
        )

    def test_player_win(self):

        state = {
            "game_over": True,
            "winner": "player",
        }

        self.assertEqual(
            get_rollout_result(state),
            0.0,
        )

    def test_draw(self):

        state = {
            "game_over": True,
            "winner": "draw",
        }

        self.assertEqual(
            get_rollout_result(state),
            0.5,
        )

    def test_non_terminal_state_raises_error(self):

        with self.assertRaises(ValueError):

            get_rollout_result({
                "game_over": False,
                "winner": None,
            })

    def test_invalid_winner_raises_error(self):

        with self.assertRaises(ValueError):

            get_rollout_result({
                "game_over": True,
                "winner": "unknown",
            })


# ============================================================
# 14. Simulation Tests
# ============================================================

class TestSimulation(unittest.TestCase):

    def setUp(self):

        state = create_ai_turn_state()

        self.simulation = create_simulation_state(
            get_ai_information(state)
        )

    def test_simulation_returns_valid_reward(self):

        result = run_simulation(self.simulation)

        self.assertIn(
            result,
            [0.0, 0.5, 1.0],
        )

    def test_simulation_does_not_modify_original_state(self):

        original = copy.deepcopy(self.simulation)

        run_simulation(self.simulation)

        self.assertEqual(
            self.simulation,
            original,
        )


# ============================================================
# 15. Backpropagation Tests
# ============================================================

class TestBackpropagation(unittest.TestCase):

    def setUp(self):

        self.state = create_ai_turn_state()

        self.root = MCTSNode(self.state)

        self.action = self.state["table"][0]

        self.child = MCTSNode(
            self.state,
            parent=self.root,
            action=self.action,
        )

    def test_updates_child_visits(self):

        backpropagate(self.child, 1.0)

        self.assertEqual(
            self.child.visits,
            1,
        )

    def test_updates_root_visits(self):

        backpropagate(self.child, 1.0)

        self.assertEqual(
            self.root.visits,
            1,
        )

    def test_updates_rewards(self):

        backpropagate(self.child, 1.0)

        self.assertEqual(
            self.child.total_reward,
            1.0,
        )

        self.assertEqual(
            self.root.total_reward,
            1.0,
        )

    def test_updates_parent_action_statistics(self):

        backpropagate(self.child, 0.5)

        self.assertEqual(
            self.root.action_stats[self.action],
            [1, 0.5],
        )

    def test_multiple_backpropagations(self):

        backpropagate(self.child, 1.0)
        backpropagate(self.child, 0.0)

        self.assertEqual(
            self.child.visits,
            2,
        )

        self.assertEqual(
            self.child.total_reward,
            1.0,
        )

        self.assertEqual(
            self.root.action_stats[self.action],
            [2, 1.0],
        )

    def test_backpropagation_through_multiple_levels(self):

        middle = MCTSNode(
            self.state,
            parent=self.root,
            action=self.action,
        )

        leaf = MCTSNode(
            self.state,
            parent=middle,
            action=self.state["table"][1],
        )

        backpropagate(leaf, 1.0)

        self.assertEqual(self.root.visits, 1)
        self.assertEqual(middle.visits, 1)
        self.assertEqual(leaf.visits, 1)

        self.assertEqual(
            self.root.action_stats[self.action],
            [1, 1.0],
        )


# ============================================================
# 16. MCTS Iteration Tests
# ============================================================

class TestMCTSIteration(unittest.TestCase):

    def setUp(self):

        state = create_ai_turn_state()

        self.root = MCTSNode(
            get_ai_information(state)
        )

    def test_one_iteration_updates_root(self):

        run_mcts_iteration(self.root)

        self.assertEqual(
            self.root.visits,
            1,
        )

    def test_multiple_iterations_update_root(self):

        for _ in range(5):
            run_mcts_iteration(self.root)

        self.assertEqual(
            self.root.visits,
            5,
        )

    def test_iteration_creates_action_statistics(self):

        run_mcts_iteration(self.root)

        self.assertTrue(
            self.root.action_stats
        )

    def test_iteration_preserves_root_visible_state(self):

        original = copy.deepcopy(self.root.state)

        run_mcts_iteration(self.root)

        self.assertEqual(
            self.root.state,
            original,
        )


# ============================================================
# 17. Main MCTS Tests
# ============================================================

class TestMainMCTS(unittest.TestCase):

    def setUp(self):
        random.seed(500)

    def test_returns_legal_action(self):

        state = create_ai_turn_state()

        action = run_mcts(
            state,
            iterations=50,
        )

        self.assertIn(
            action,
            state["table"],
        )

    def test_does_not_modify_original_state(self):

        state = create_ai_turn_state()

        original = copy.deepcopy(state)

        run_mcts(
            state,
            iterations=50,
        )

        self.assertEqual(state, original)

    def test_finds_immediate_win(self):

        state, winning_item = create_immediate_win_state()

        if state is None:
            self.skipTest(
                "No naturally generated immediate-win state found."
            )

        result = run_mcts(
            state,
            iterations=10,
        )

        self.assertEqual(
            result,
            winning_item,
        )

    def test_rejects_zero_iterations(self):

        state = create_ai_turn_state()

        with self.assertRaises(ValueError):
            run_mcts(state, iterations=0)

    def test_rejects_negative_iterations(self):

        state = create_ai_turn_state()

        with self.assertRaises(ValueError):
            run_mcts(state, iterations=-10)

    def test_rejects_boolean_iterations(self):

        state = create_ai_turn_state()

        with self.assertRaises(ValueError):
            run_mcts(state, iterations=True)

    def test_rejects_float_iterations(self):

        state = create_ai_turn_state()

        with self.assertRaises(ValueError):
            run_mcts(state, iterations=10.5)

    def test_rejects_finished_game(self):

        state = create_ai_turn_state()

        state["game_over"] = True

        with self.assertRaises(ValueError):
            run_mcts(state)

    def test_rejects_wrong_turn(self):

        state = create_ai_turn_state()

        state["current_turn"] = "player"

        with self.assertRaises(ValueError):
            run_mcts(state)

    def test_empty_table_returns_none(self):

        state = create_ai_turn_state()

        state["table"] = []

        result = run_mcts(state)

        self.assertIsNone(result)

    def test_rejects_missing_hidden_recipe_candidates(self):

        state = create_ai_turn_state()

        with patch(
            "src.Game.algorithms.MCTS.get_possible_player_recipes",
            return_value=[],
        ):

            with self.assertRaises(ValueError):
                run_mcts(state)


# ============================================================
# 18. Information Leakage Tests
# ============================================================

class TestInformationLeakage(unittest.TestCase):

    def setUp(self):
        random.seed(600)
        self.state = create_ai_turn_state()

    def test_player_recipe_not_in_ai_information(self):

        info = get_ai_information(self.state)

        self.assertNotIn(
            "player_recipe",
            info,
        )

    def test_observation_key_ignores_player_recipe(self):

        first = copy.deepcopy(self.state)
        second = copy.deepcopy(self.state)

        second["player_recipe"] = {
            "name": "Another Recipe",
            "ingredients": ["X", "Y", "Z"],
        }

        self.assertEqual(
            get_observation_key(first),
            get_observation_key(second),
        )

    def test_ai_information_contains_no_player_recipe_values(self):

        info = get_ai_information(self.state)

        self.assertNotIn(
            "player_recipe",
            info,
        )

        self.assertNotIn(
            "player_recipe",
            info.keys(),
        )

        # Ingredient overlap is allowed because ingredients
        # may also be visible on the table or collected.


# ============================================================
# 19. Repeated Game Integration Tests
# ============================================================

class TestRepeatedGames(unittest.TestCase):

    def test_multiple_games_finish_without_errors(self):

        random.seed(700)

        for _ in range(10):

            state = create_game_state()

            while not state["game_over"]:

                current_player = state["current_turn"]

                if current_player == "ai":

                    action = run_mcts(
                        state,
                        iterations=10,
                    )

                else:

                    action = random.choice(
                        state["table"]
                    )

                self.assertIn(
                    action,
                    state["table"],
                )

                make_move(
                    state,
                    current_player,
                    action,
                )

            self.assertIn(
                state["winner"],
                ["ai", "player", "draw"],
            )


# ============================================================
# 20. Data Consistency Tests
# ============================================================

class TestDataConsistency(unittest.TestCase):

    def test_recipes_have_correct_size(self):

        for recipe in GAME_RECIPES:

            self.assertEqual(
                len(recipe["ingredients"]),
                GAME_RECIPE_SIZE,
            )

    def test_recipe_ingredients_exist(self):

        valid_ingredients = set(GAME_INGREDIENTS)

        for recipe in GAME_RECIPES:

            for ingredient in recipe["ingredients"]:

                self.assertIn(
                    ingredient,
                    valid_ingredients,
                )

    def test_recipe_has_no_duplicate_ingredients(self):

        for recipe in GAME_RECIPES:

            self.assertEqual(
                len(recipe["ingredients"]),
                len(set(recipe["ingredients"])),
            )

    def test_table_size_is_positive(self):

        self.assertGreater(
            GAME_TABLE_SIZE,
            0,
        )


# ============================================================
# Run Tests
# ============================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)