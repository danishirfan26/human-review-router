import unittest

from router import Inspection, automatic_action, evaluate, make_demo, route


class ReviewRouterTests(unittest.TestCase):
    def test_higher_impact_changes_optimal_automatic_action(self):
        self.assertEqual(automatic_action(Inspection("A", 0.25, 1))[0], "pass")
        self.assertEqual(automatic_action(Inspection("B", 0.25, 4))[0], "flag")

    def test_capacity_and_positive_savings(self):
        cases = [Inspection("A", 0.29, 1), Inspection("B", 0.01, 1), Inspection("C", 0.1, 4)]
        self.assertEqual(route(cases, 1), {"A": "pass", "B": "pass", "C": "review"})
        self.assertEqual(route(cases, 10), {"A": "review", "B": "pass", "C": "review"})

    def test_ties_use_stable_ids(self):
        cases = [Inspection("B", 0.25, 4), Inspection("A", 0.25, 4)]
        self.assertEqual(route(cases, 1), {"B": "flag", "A": "review"})

    def test_fixture_cost_policy_reduces_expected_loss(self):
        cases, outcomes = make_demo()
        model = evaluate(cases, outcomes, route(cases, 30))
        baseline = evaluate(cases, outcomes, route(cases, 30, "uncertainty"))
        self.assertEqual(model["reviewed"], 30)
        self.assertLess(model["expected_loss"], baseline["expected_loss"])

    def test_rejects_invalid_probabilities_budgets_and_ids(self):
        with self.assertRaises(ValueError):
            Inspection("A", float("nan"), 1)
        case = Inspection("A", 0.2, 1)
        with self.assertRaises(ValueError):
            route([case], -1)
        with self.assertRaises(ValueError):
            route([case, case], 1)


if __name__ == "__main__":
    unittest.main()
