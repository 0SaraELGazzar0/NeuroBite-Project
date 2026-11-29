tests/test_evaluation.py (الملف كامل):

import unittest

from src.Game.algorithms.evaluation import evaluate_state


def make_state(player_recipe, ai_recipe, player_items, ai_items):
    return {
        "player_recipe": {"ingredients": player_recipe},
        "ai_recipe": {"ingredients": ai_recipe},
        "player_items": player_items,
        "ai_items": ai_items,
    }


class TestEvaluation(unittest.TestCase):

    def test_empty_state(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"), [], [])
        self.assertEqual(evaluate_state(state), 0)

    def test_example(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           ["pasta", "milk"], ["chicken", "cheese"])
        self.assertEqual(evaluate_state(state), -5)

    def test_ai_ahead(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           [], ["chicken", "rice"])
        self.assertEqual(evaluate_state(state), 20)

    def test_ai_blocking(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           [], ["pasta"])
        self.assertEqual(evaluate_state(state), 5)

    def test_shared_for_ai(self):
        state = make_state(("pasta", "milk", "water"), ("chicken", "rice", "water"),
                           [], ["water"])
        self.assertEqual(evaluate_state(state), 15)

    def test_player_blocking(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           ["chicken"], [])
        self.assertEqual(evaluate_state(state), -5)

    def test_shared_for_player(self):
        state = make_state(("pasta", "milk", "water"), ("chicken", "rice", "water"),
                           ["water"], [])
        self.assertEqual(evaluate_state(state), -15)

    def test_mutual_blocking(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           ["chicken"], ["pasta"])
        self.assertEqual(evaluate_state(state), 0)

    def test_neutral_item(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           ["salt"], ["oil"])
        self.assertEqual(evaluate_state(state), 0)

    def test_ai_completes_recipe(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           [], ["chicken", "rice", "water"])
        self.assertEqual(evaluate_state(state), 30)

    def test_player_completes_recipe(self):
        state = make_state(("pasta", "milk", "cheese"), ("chicken", "rice", "water"),
                           ["pasta", "milk", "cheese"], [])
        self.assertEqual(evaluate_state(state), -30)


if __name__ == "__main__":
    unittest.main()
