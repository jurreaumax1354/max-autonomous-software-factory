import unittest

from factory.runtime.scaffolds import Case, Scaffold
from factory.runtime.tier_micro import build_program


class MicroProductionTests(unittest.TestCase):
    def setUp(self):
        namespace = {"__name__": "queue_fixture"}
        exec(build_program(Scaffold, Case).source, namespace)
        self.plan = namespace["plan_queue"]

    def test_ties_and_budget_are_stable_for_reordered_input(self):
        tasks = [
            {"id": name, "priority": 4, "minutes": time, "label": "work"}
            for name, time in (("c", 2), ("a", 5), ("b", 4))
        ]
        expected = {"selected": ["a", "c"], "minutes_remaining": 0}
        self.assertEqual(self.plan(tasks, 7), expected)
        self.assertEqual(self.plan(tasks[::-1], 7), expected)

    def test_corrupt_queue_is_rejected_even_for_unselected_label(self):
        row = {"id": "one", "priority": True, "minutes": 1, "label": "other"}
        with self.assertRaises(ValueError):
            self.plan([row], 10, "work")
        row["priority"] = 1
        with self.assertRaises(ValueError):
            self.plan([row, row], 10)
